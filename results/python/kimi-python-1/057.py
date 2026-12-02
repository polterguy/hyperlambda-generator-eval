import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute("SELECT AVG(rating) FROM suppliers")
        row = cursor.fetchone()
        mean = row[0] if row else None
    finally:
        conn.close()

    return {"mean": mean}
