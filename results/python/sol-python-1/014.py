import sqlite3
from contextlib import closing

from runtime import db_path


def handle(args, request, response):
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        cheapest, priciest = connection.execute(
            "SELECT MIN(price), MAX(price) FROM products"
        ).fetchone()
    return {"cheapest": cheapest, "priciest": priciest}
