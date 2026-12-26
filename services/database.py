"""Base de données SQLite locale."""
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
    ensure_directories()
    with get_connection() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS conversations (
          id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL DEFAULT 'Nouvelle conversation',
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS messages (
          id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER NOT NULL,
          role TEXT NOT NULL CHECK(role IN ('user','assistant','system')), content TEXT NOT NULL,
          created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY(conversation_id) REFERENCES conversations(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS document_references (
          id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, file_path TEXT NOT NULL UNIQUE,
          file_type TEXT, keywords TEXT, notes TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
        CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id);
        CREATE INDEX IF NOT EXISTS idx_documents_title ON document_references(title);
        """)
def new_conversation(title="Nouvelle conversation"):
    with get_connection() as con:
        cur=con.execute("INSERT INTO conversations(title) VALUES(?)",(title,))
        return cur.lastrowid
def save_message(conversation_id, role, content):
    with get_connection() as con:
        con.execute("INSERT INTO messages(conversation_id,role,content) VALUES(?,?,?)",(conversation_id,role,content))
        con.execute("UPDATE conversations SET updated_at=CURRENT_TIMESTAMP WHERE id=?",(conversation_id,))
def list_conversations():
    with get_connection() as con:
        return con.execute("SELECT * FROM conversations ORDER BY updated_at DESC").fetchall()
def get_messages(conversation_id):
    with get_connection() as con:
        return con.execute("SELECT * FROM messages WHERE conversation_id=? ORDER BY id",(conversation_id,)).fetchall()
def add_document(title,path,file_type,keywords="",notes=""):
    with get_connection() as con:
        con.execute("INSERT OR REPLACE INTO document_references(title,file_path,file_type,keywords,notes) VALUES(?,?,?,?,?)",(title,path,file_type,keywords,notes))
def search_documents(query=""):
    with get_connection() as con:
        like=f"%{query}%"
        return con.execute("SELECT * FROM document_references WHERE title LIKE ? OR keywords LIKE ? OR notes LIKE ? ORDER BY title",(like,like,like)).fetchall()
