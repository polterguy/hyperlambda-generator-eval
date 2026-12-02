import sqlite3
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            'SELECT supplier_id, name FROM suppliers WHERE country = ? ORDER BY supplier_id ASC',
            ("France",),
        )
        rows = [{"supplier_id": row[0], "name": row[1]} for row in cursor.fetchall()]
    finally:
        conn.close()
    return rows
