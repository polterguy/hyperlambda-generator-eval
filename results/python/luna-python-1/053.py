from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    title = args.get("title")
    price = args.get("price")
    added = args.get("added")

    if not isinstance(title, str):
        raise HttpError(400, "title must be a string")

    if isinstance(price, bool) or price is None:
        raise HttpError(400, "price must be a decimal")
    try:
        decimal_price = Decimal(str(price))
        if not decimal_price.is_finite():
            raise ValueError
    except (InvalidOperation, ValueError):
        raise HttpError(400, "price must be a finite decimal")

    if not isinstance(added, str):
        raise HttpError(400, "added must be an ISO 8601 date")
    try:
        try:
            date.fromisoformat(added)
        except ValueError:
            datetime.fromisoformat(added.replace("Z", "+00:00"))
    except ValueError:
        raise HttpError(400, "added must be an ISO 8601 date")

    import sqlite3

    with sqlite3.connect(db_path("generator_eval")) as connection:
        cursor = connection.execute(
            "INSERT INTO products (title, price, added) VALUES (?, ?, ?)",
            (title, str(decimal_price), added),
        )
        return {"id": cursor.lastrowid}
