import sqlite3

from runtime import db_path


def handle(args, request, response):
    counts = {}
    for name in ("chinook", "generator_eval"):
        with sqlite3.connect(db_path(name)) as conn:
            counts[name] = conn.execute(
                "SELECT COUNT(*) FROM sqlite_master "
                "WHERE type = 'table' AND name NOT LIKE 'sqlite\\_%' ESCAPE '\\'"
            ).fetchone()[0]
    return counts
