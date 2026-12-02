import math
import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    title = args.get("title")
    if not isinstance(title, str):
        raise HttpError(400, "title is required and must be a string")

    price = args.get("price")
    if type(price) not in (int, float):
        raise HttpError(400, "price is required and must be a decimal number")
    try:
        if not math.isfinite(price):
            raise ValueError
        if type(price) is int and not -(2**63) <= price < 2**63:
            price = float(price)
    except (OverflowError, ValueError):
        raise HttpError(400, "price must be a finite decimal number") from None

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            conn.execute("BEGIN")
            cursor = conn.execute(
                "INSERT INTO products (title, price) VALUES (?, ?)",
                (title, price),
            )
            product_id = cursor.lastrowid

    return product_id
