import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute("SELECT name FROM suppliers ORDER BY name")
        names = [row[0] for row in cursor.fetchall()]
    finally:
        conn.close()
    return names
