from runtime import HttpError, path, virtual, db_path, log
import sqlite3


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute("SELECT MAX(placed) FROM purchase_orders").fetchone()
        return {"latest": row[0]}
    finally:
        conn.close()
