import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute("SELECT AVG(rating) FROM suppliers")
        row = cur.fetchone()
        mean = row[0] if row is not None else None
    finally:
        conn.close()
    return {"mean": mean}
