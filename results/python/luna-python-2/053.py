from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    title = args.get("title")
    if not isinstance(title, str):
        raise HttpError(400, "title must be a string")

    raw_price = args.get("price")
    if raw_price is None or isinstance(raw_price, bool):
        raise HttpError(400, "price must be a decimal")
    try:
        price = Decimal(str(raw_price))
        if not price.is_finite():
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        raise HttpError(400, "price must be a decimal")

    raw_added = args.get("added")
    if not isinstance(raw_added, str):
        raise HttpError(400, "added must be an ISO 8601 date")
    try:
        added = datetime.fromisoformat(raw_added.replace("Z", "+00:00")).isoformat()
    except ValueError:
        try:
            added = date.fromisoformat(raw_added).isoformat()
        except ValueError:
            raise HttpError(400, "added must be an ISO 8601 date")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "INSERT INTO products (title, price, added) VALUES (?, ?, ?)",
            (title, str(price), added),
        )
        inserted_id = cursor.lastrowid

    return {"id": inserted_id}
