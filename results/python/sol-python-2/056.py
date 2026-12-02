import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        return [
            name
            for (name,) in conn.execute(
                "SELECT name FROM suppliers ORDER BY name COLLATE NOCASE, name"
            )
        ]
