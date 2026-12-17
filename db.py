import sqlite3
import os

DEFAULT_DB_PATH = "ders_notlari.db"

def get_db_connection(db_path=None):
    target_db = db_path or os.environ.get("DB_PATH", DEFAULT_DB_PATH)
    conn = sqlite3.connect(target_db)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path=None):
    conn = get_db_connection(db_path)
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
