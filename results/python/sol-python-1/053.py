import sqlite3
from contextlib import closing
from datetime import date
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    title = args.get("title")
    if not isinstance(title, str):
        raise HttpError(400, "title must be a string")

    raw_price = args.get("price")
    if isinstance(raw_price, bool) or not isinstance(raw_price, (str, int, float)):
        raise HttpError(400, "price must be a finite decimal")
    try:
        price = Decimal(str(raw_price))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "price must be a finite decimal") from None
    if not price.is_finite():
        raise HttpError(400, "price must be a finite decimal")

    raw_added = args.get("added")
    if not isinstance(raw_added, str):
        raise HttpError(400, "added must be an ISO 8601 date")
    try:
        added = date.fromisoformat(raw_added)
    except ValueError:
        raise HttpError(400, "added must be an ISO 8601 date") from None

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            cursor = connection.execute(
                "INSERT INTO products (title, price, added) VALUES (?, ?, ?)",
                (title, str(price), added.isoformat()),
            )
            product_id = cursor.lastrowid

    return {"id": product_id}
