import sqlite3
from runtime import db_path


def handle(args, request, response):
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            "SELECT MIN(price), MAX(price) FROM products"
        ).fetchone()
    finally:
        conn.close()

    cheapest, priciest = row if row else (None, None)
    return {"cheapest": cheapest, "priciest": priciest}
