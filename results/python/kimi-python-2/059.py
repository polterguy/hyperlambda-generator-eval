import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute("SELECT MAX(placed) FROM purchase_orders")
        row = cur.fetchone()
    finally:
        conn.close()

    return {"latest": row[0] if row else None}
