import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            "SELECT name FROM suppliers WHERE supplier_id = ?", (4,)
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        raise HttpError(404, "supplier with supplier_id 4 not found")

    return {"shout": row[0].upper()}
