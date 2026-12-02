import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT name FROM suppliers WHERE supplier_id = ?", (4,)
        )
        row = cursor.fetchone()
    finally:
        conn.close()

    if row is None or row[0] is None:
        raise HttpError(404, "Supplier with supplier_id 4 not found")

    return {"shout": row[0].upper()}
