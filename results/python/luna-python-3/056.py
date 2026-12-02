import sqlite3
from runtime import db_path

def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        rows = conn.execute(
            "SELECT name FROM suppliers ORDER BY name"
        ).fetchall()
    return [row[0] for row in rows]
