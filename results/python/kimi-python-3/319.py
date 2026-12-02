import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("CREATE TABLE scratch (n INTEGER)")
        conn.execute("INSERT INTO scratch (n) VALUES (1)")
        conn.rollback()

        row = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'scratch'"
        ).fetchone()
        exists = row is not None
    finally:
        conn.close()

    return {"exists": exists}
