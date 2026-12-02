import sqlite3
from contextlib import closing
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    title = args.get("title")
    if not isinstance(title, str):
        raise HttpError(400, "title is required and must be a string")

    raw_price = args.get("price")
    if isinstance(raw_price, bool) or not isinstance(raw_price, (str, int, float)):
        raise HttpError(400, "price is required and must be a finite decimal")

    try:
        price = Decimal(str(raw_price))
    except InvalidOperation:
        raise HttpError(400, "price must be a finite decimal") from None
    if not price.is_finite():
        raise HttpError(400, "price must be a finite decimal")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            connection.execute("BEGIN")
            cursor = connection.execute(
                "INSERT INTO products (title, price) VALUES (?, ?)",
                (title, str(price)),
            )
            product_id = cursor.lastrowid

    return product_id
