import sqlite3

from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            'SELECT MAX("placed") FROM "purchase_orders"'
        ).fetchone()
    finally:
        conn.close()
    return {"latest": row[0] if row else None}
