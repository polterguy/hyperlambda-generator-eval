import sqlite3
from runtime import db_path


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute(
            "SELECT MIN(price), MAX(price) FROM products"
        ).fetchone()
    return {"cheapest": row[0], "priciest": row[1]}
