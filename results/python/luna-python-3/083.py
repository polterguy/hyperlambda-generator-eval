from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    counts = {}

    for name in ("chinook", "generator_eval"):
        try:
            with sqlite3.connect(db_path(name)) as conn:
                counts[name] = conn.execute(
                    """
                    SELECT COUNT(*)
                    FROM sqlite_master
                    WHERE type = 'table'
                      AND substr(name, 1, 7) != 'sqlite_'
                    """
                ).fetchone()[0]
        except sqlite3.Error:
            raise HttpError(500, f"Could not read the {name} database")

    return counts
