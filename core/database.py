import sqlite3
from pathlib import Path

DB_PATH = Path("data/database_rt.db")


def get_connection() -> sqlite3.Connection:
    """Membuka koneksi SQLite dengan hasil baris berbentuk dictionary."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def execute_query(query: str, params: tuple = ()) -> int:
    """Menjalankan perintah INSERT, UPDATE, atau DELETE."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return cursor.lastrowid


def fetch_all(query: str, params: tuple = ()) -> list[dict]:
    """Mengambil banyak data sekaligus dalam bentuk list of dict."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]


def fetch_one(query: str, params: tuple = ()) -> dict | None:
    """Mengambil satu baris data dalam bentuk dict."""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None
