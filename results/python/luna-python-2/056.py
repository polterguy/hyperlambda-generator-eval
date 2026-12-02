import sqlite3

from runtime import db_path


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as connection:
        rows = connection.execute(
            'SELECT name FROM suppliers ORDER BY name COLLATE NOCASE'
        ).fetchall()
    return [str(row[0]) for row in rows]
