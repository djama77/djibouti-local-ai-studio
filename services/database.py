"""Base SQLite locale : conversations, catalogue et index documentaire."""
import re
import sqlite3
import unicodedata
from contextlib import contextmanager
from typing import Iterator
from config.settings import DATABASE_PATH, ensure_directories


def normalize_search_text(value):
    """Normalise accents et casse pour une recherche tolérante."""
    value = unicodedata.normalize("NFKD", value or "")
    return "".join(char for char in value if not unicodedata.combining(char)).casefold()


def tokenize_query(query):
    normalized = normalize_search_text(query)
    return list(dict.fromkeys(re.findall(r"[a-z0-9][a-z0-9'-]{1,}", normalized)))


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    ensure_directories()
    con = sqlite3.connect(DATABASE_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def initialize_database():
    """Crée les tables et met à niveau le schéma sans effacer l'existant."""
    ensure_directories()
    with get_connection() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS conversations (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          title TEXT NOT NULL DEFAULT 'Nouvelle conversation',
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS messages (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          conversation_id INTEGER NOT NULL,
          role TEXT NOT NULL CHECK(role IN ('user','assistant','system')),
          content TEXT NOT NULL,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY(conversation_id) REFERENCES conversations(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS document_references (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          title TEXT NOT NULL,
          file_path TEXT NOT NULL UNIQUE,
          file_type TEXT,
          keywords TEXT,
          notes TEXT,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS document_chunks (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          document_id INTEGER NOT NULL,
          page_number INTEGER,
          chunk_text TEXT NOT NULL,
          FOREIGN KEY(document_id) REFERENCES document_references(id) ON DELETE CASCADE);
        CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id);
        CREATE INDEX IF NOT EXISTS idx_documents_title ON document_references(title);
        CREATE INDEX IF NOT EXISTS idx_chunks_document ON document_chunks(document_id);
        """)
        doc_columns = {row["name"] for row in con.execute("PRAGMA table_info(document_references)")}
        for name, declaration in (
            ("category", "TEXT NOT NULL DEFAULT 'Autres documents'"),
            ("year", "TEXT"),
            ("source_org", "TEXT"),
            ("indexed_at", "TEXT"),
        ):
            if name not in doc_columns:
                con.execute(f"ALTER TABLE document_references ADD COLUMN {name} {declaration}")
        chunk_columns = {row["name"] for row in con.execute("PRAGMA table_info(document_chunks)")}
        if "normalized_text" not in chunk_columns:
            con.execute("ALTER TABLE document_chunks ADD COLUMN normalized_text TEXT NOT NULL DEFAULT ''")
        rows = con.execute(
            "SELECT id, chunk_text FROM document_chunks WHERE normalized_text=''"
        ).fetchall()
        for row in rows:
            con.execute("UPDATE document_chunks SET normalized_text=? WHERE id=?",
                        (normalize_search_text(row["chunk_text"]), row["id"]))


def new_conversation(title="Nouvelle conversation"):
    with get_connection() as con:
        cur = con.execute("INSERT INTO conversations(title) VALUES(?)", (title,))
        return cur.lastrowid


def save_message(conversation_id, role, content):
    with get_connection() as con:
        con.execute("INSERT INTO messages(conversation_id,role,content) VALUES(?,?,?)",
                    (conversation_id, role, content))
        con.execute("UPDATE conversations SET updated_at=CURRENT_TIMESTAMP WHERE id=?",
                    (conversation_id,))


def list_conversations():
    with get_connection() as con:
        return con.execute("SELECT * FROM conversations ORDER BY updated_at DESC").fetchall()


def get_messages(conversation_id):
    with get_connection() as con:
        return con.execute("SELECT * FROM messages WHERE conversation_id=? ORDER BY id",
                           (conversation_id,)).fetchall()


def add_document(title, path, file_type, keywords="", notes="",
                 category="Autres documents", year="", source_org=""):
    with get_connection() as con:
        con.execute("""
          INSERT INTO document_references
            (title,file_path,file_type,keywords,notes,category,year,source_org)
          VALUES(?,?,?,?,?,?,?,?)
          ON CONFLICT(file_path) DO UPDATE SET
            title=excluded.title, file_type=excluded.file_type,
            keywords=excluded.keywords, notes=excluded.notes,
            category=excluded.category, year=excluded.year,
            source_org=excluded.source_org
        """, (title, path, file_type, keywords, notes, category, year, source_org))
        return con.execute("SELECT id FROM document_references WHERE file_path=?",
                           (path,)).fetchone()["id"]


def search_documents(query="", category=None):
    with get_connection() as con:
        sql = "SELECT * FROM document_references WHERE 1=1"
        params = []
        if query.strip():
            like = f"%{query.strip()}%"
            normalized_like = f"%{normalize_search_text(query.strip())}%"
            sql += """ AND (title LIKE ? OR keywords LIKE ? OR notes LIKE ?
                      OR source_org LIKE ? OR year LIKE ? OR LOWER(title) LIKE ?)"""
            params.extend([like, like, like, like, like, normalized_like])
        if category and category != "Toutes les catégories":
            sql += " AND category=?"
            params.append(category)
        sql += " ORDER BY category, title"
        return con.execute(sql, params).fetchall()


def save_document_chunks(document_id, pages, chunk_size=1800, overlap=180):
    """Découpe le texte en passages et conserve leur page et leur forme normalisée."""
    with get_connection() as con:
        con.execute("DELETE FROM document_chunks WHERE document_id=?", (document_id,))
        for page_number, page_text in pages:
            page_text = (page_text or "").strip()
            if not page_text:
                continue
            start = 0
            while start < len(page_text):
                end = min(start + chunk_size, len(page_text))
                chunk = page_text[start:end].strip()
                if chunk:
                    con.execute(
                        """INSERT INTO document_chunks
                           (document_id,page_number,chunk_text,normalized_text)
                           VALUES(?,?,?,?)""",
                        (document_id, int(page_number or 1), chunk, normalize_search_text(chunk)))
                if end >= len(page_text):
                    break
                start = max(end - overlap, start + 1)
        con.execute("UPDATE document_references SET indexed_at=CURRENT_TIMESTAMP WHERE id=?",
                    (document_id,))


def search_document_chunks(query, category=None, limit=8, document_id=None):
    """Recherche locale accent-insensible avec classement par pertinence."""
    words = tokenize_query(query)
    if not words:
        return []
    clauses = " OR ".join(["c.normalized_text LIKE ?" for _ in words])
    params = [f"%{word}%" for word in words]
    sql = f"""
      SELECT c.page_number, c.chunk_text, c.normalized_text, d.title, d.category,
             d.file_path, d.id AS document_id
      FROM document_chunks c
      JOIN document_references d ON d.id=c.document_id
      WHERE ({clauses})
    """
    if category and category != "Toutes les catégories":
        sql += " AND d.category=?"
        params.append(category)
    if document_id is not None:
        sql += " AND d.id=?"
        params.append(int(document_id))
    sql += " LIMIT 1500"
    with get_connection() as con:
        rows = con.execute(sql, params).fetchall()
    normalized_query = normalize_search_text(query).strip()
    scored = []
    for row in rows:
        content = row["normalized_text"] or normalize_search_text(row["chunk_text"])
        present = [word for word in words if word in content]
        if not present:
            continue
        coverage = len(present) / len(words)
        frequency = sum(min(content.count(word), 5) for word in present)
        phrase_bonus = 8 if normalized_query and normalized_query in content else 0
        all_terms_bonus = 5 if len(present) == len(words) else 0
        score = coverage * 20 + frequency + phrase_bonus + all_terms_bonus
        scored.append((score, row, present, coverage))
    scored.sort(key=lambda item: (-item[0], item[1]["title"].casefold(), item[1]["page_number"] or 0))
    results = []
    for score, row, present, coverage in scored[:max(1, min(int(limit), 30))]:
        item = dict(row)
        item["score"] = round(score, 2)
        item["matched_terms"] = present
        item["coverage"] = round(coverage, 2)
        results.append(item)
    return results


def get_document_by_path(path):
    with get_connection() as con:
        return con.execute("SELECT * FROM document_references WHERE file_path=?", (path,)).fetchone()


def count_indexed_documents():
    with get_connection() as con:
        return con.execute(
            "SELECT COUNT(*) FROM document_references WHERE indexed_at IS NOT NULL"
        ).fetchone()[0]


def list_document_chunks(document_id, limit=12):
    with get_connection() as con:
        sql = """SELECT page_number, chunk_text FROM document_chunks
                 WHERE document_id=? ORDER BY page_number, id LIMIT ?"""
        return con.execute(sql, (document_id, max(1, min(int(limit), 30)))).fetchall()


def list_indexed_documents(category=None):
    sql = """SELECT d.id, d.title, d.category, d.year, d.source_org,
                    COUNT(c.id) AS passage_count
             FROM document_references d
             JOIN document_chunks c ON c.document_id=d.id
             WHERE d.indexed_at IS NOT NULL"""
    params = []
    if category and category != "Toutes les catégories":
        sql += " AND d.category=?"
        params.append(category)
    sql += " GROUP BY d.id ORDER BY d.category, d.title"
    with get_connection() as con:
        return con.execute(sql, params).fetchall()
