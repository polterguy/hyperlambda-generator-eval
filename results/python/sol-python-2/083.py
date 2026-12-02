import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    counts = {}
    for name in ("chinook", "generator_eval"):
        with closing(sqlite3.connect(db_path(name))) as connection:
            counts[name] = connection.execute(
                """
                SELECT COUNT(*)
                FROM main.sqlite_schema
                WHERE type = 'table'
                  AND lower(substr(name, 1, 7)) <> 'sqlite_'
                """
            ).fetchone()[0]
    return counts
