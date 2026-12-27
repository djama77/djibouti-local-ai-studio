"""Base SQLite locale : conversations, catalogue et index documentaire."""
import re
import sqlite3
from contextlib import contextmanager
from typing import Iterator
from config.settings import DATABASE_PATH, ensure_directories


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
    """Crée les tables et ajoute les colonnes manquantes sans effacer l'existant."""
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
        columns = {row["name"] for row in con.execute("PRAGMA table_info(document_references)")}
        for name, declaration in (
            ("category", "TEXT NOT NULL DEFAULT 'Autres documents'"),
            ("year", "TEXT"),
            ("source_org", "TEXT"),
            ("indexed_at", "TEXT"),
        ):
            if name not in columns:
                con.execute(f"ALTER TABLE document_references ADD COLUMN {name} {declaration}")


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
            sql += " AND (title LIKE ? OR keywords LIKE ? OR notes LIKE ? OR source_org LIKE ? OR year LIKE ?)"
            params.extend([like] * 5)
        if category and category != "Toutes les catégories":
            sql += " AND category=?"
            params.append(category)
        sql += " ORDER BY category, title"
        return con.execute(sql, params).fetchall()


def save_document_chunks(document_id, pages, chunk_size=1800, overlap=180):
    """Indexe le texte par petits passages, en conservant la page source."""
    with get_connection() as con:
        con.execute("DELETE FROM document_chunks WHERE document_id=?", (document_id,))
        for page_number, page_text in pages:
            text = (page_text or "").strip()
            if not text:
                continue
            start = 0
            while start < len(text):
                end = min(start + chunk_size, len(text))
                chunk = text[start:end].strip()
                if chunk:
                    con.execute(
                        "INSERT INTO document_chunks(document_id,page_number,chunk_text) VALUES(?,?,?)",
                        (document_id, int(page_number or 1), chunk))
                if end >= len(text):
                    break
                start = max(end - overlap, start + 1)
        con.execute("UPDATE document_references SET indexed_at=CURRENT_TIMESTAMP WHERE id=?",
                    (document_id,))


def search_document_chunks(query, category=None, limit=8, document_id=None):
    """Recherche lexicale locale ; ne nécessite ni Internet ni moteur vectoriel."""
    words = list(dict.fromkeys(re.findall(r"[\w'-]{3,}", query.lower(), flags=re.UNICODE)))
    if not words:
        return []
    clauses = " OR ".join(["LOWER(c.chunk_text) LIKE ?" for _ in words])
    params = [f"%{word}%" for word in words]
    sql = f"""
      SELECT c.page_number, c.chunk_text, d.title, d.category, d.file_path,
             d.id AS document_id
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
    with get_connection() as con:
        rows = con.execute(sql, params).fetchall()
    scored = []
    for row in rows:
        lowered = row["chunk_text"].lower()
        score = sum(lowered.count(word) for word in words)
        scored.append((score, row))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [row for score, row in scored[:max(1, min(int(limit), 20))] if score > 0]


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
        return con.execute(
            "SELECT page_number, chunk_text FROM document_chunks WHERE document_id=? ORDER BY page_number, id LIMIT ?",
            (document_id, max(1, min(int(limit), 30)))
        ).fetchall()
