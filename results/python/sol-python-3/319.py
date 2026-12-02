import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        conn.execute("BEGIN")
        try:
            conn.execute("CREATE TABLE IF NOT EXISTS main.scratch (n INTEGER)")
            conn.execute("INSERT INTO main.scratch (n) VALUES (?)", (1,))
        finally:
            conn.rollback()

        exists = conn.execute(
            "SELECT 1 FROM main.sqlite_schema "
            "WHERE type = 'table' AND name = ? COLLATE NOCASE",
            ("scratch",),
        ).fetchone() is not None

    return {"exists": exists}
