from runtime import db_path
import sqlite3


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute("SELECT MAX(placed) FROM purchase_orders").fetchone()
    return {"latest": row[0]}
