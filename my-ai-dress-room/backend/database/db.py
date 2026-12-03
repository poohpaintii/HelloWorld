import sqlite3
from contextlib import contextmanager
from config import DB_PATH


def init_db() -> None:
    with get_conn() as c:
        c.execute("""CREATE TABLE IF NOT EXISTS looks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            model_id TEXT NOT NULL,
            garment_ids TEXT NOT NULL,
            result_path TEXT,
            status TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def log_look(model_id: str, garment_ids: list[str], result_path: str | None, status: str) -> int:
    with get_conn() as c:
        cur = c.execute(
            "INSERT INTO looks (model_id, garment_ids, result_path, status) VALUES (?,?,?,?)",
            (model_id, ",".join(garment_ids), result_path, status))
        return cur.lastrowid
