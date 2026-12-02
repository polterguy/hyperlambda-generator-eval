import sqlite3
from runtime import HttpError, path, virtual, db_path, log


def _count_tables(name):
    conn = sqlite3.connect(db_path(name))
    try:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
        return sum(not row[0].startswith("sqlite_") for row in rows)
    finally:
        conn.close()


def handle(args, request, response):
    return {
        "chinook": _count_tables("chinook"),
        "generator_eval": _count_tables("generator_eval"),
    }
