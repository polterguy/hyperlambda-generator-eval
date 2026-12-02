from runtime import db_path
import sqlite3


def handle(args, request, response):
    with sqlite3.connect(db_path("generator_eval")) as conn:
        cheapest, priciest = conn.execute(
            "SELECT MIN(price), MAX(price) FROM products"
        ).fetchone()

    return {"cheapest": cheapest, "priciest": priciest}
