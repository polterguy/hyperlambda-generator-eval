import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN")
        try:
            conn.execute("CREATE TABLE IF NOT EXISTS scratch (n INTEGER)")
            conn.execute("INSERT INTO scratch (n) VALUES (1)")
        finally:
            conn.rollback()

        exists = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
            ("scratch",),
        ).fetchone() is not None
        return {"exists": exists}
    finally:
        conn.close()
