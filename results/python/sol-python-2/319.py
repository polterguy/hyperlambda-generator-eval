import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        conn.execute("BEGIN")
        try:
            conn.execute("CREATE TABLE IF NOT EXISTS scratch (n INTEGER)")
            conn.execute("INSERT INTO scratch (n) VALUES (1)")
        finally:
            conn.rollback()

        exists = conn.execute(
            "SELECT EXISTS ("
            "SELECT 1 FROM main.sqlite_schema "
            "WHERE type = 'table' AND name = ? COLLATE NOCASE"
            ")",
            ("scratch",),
        ).fetchone()[0]
        return {"exists": bool(exists)}
