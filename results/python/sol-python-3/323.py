import math
import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    title = args.get("title")
    if not isinstance(title, str):
        raise HttpError(400, "title must be a string")

    price = args.get("price")
    if type(price) not in (int, float):
        raise HttpError(400, "price must be a decimal number")

    if type(price) is int and not -(2**63) <= price < 2**63:
        try:
            price = float(price)
        except OverflowError:
            raise HttpError(400, "price is out of range") from None
    if not math.isfinite(price):
        raise HttpError(400, "price must be finite")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            connection.execute("BEGIN")
            cursor = connection.execute(
                "INSERT INTO products (title, price) VALUES (?, ?)",
                (title, price),
            )
            product_id = cursor.lastrowid

    return product_id
