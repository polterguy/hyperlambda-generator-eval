import math
import re
import sqlite3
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
        if not price.is_finite() or not math.isfinite(float(price)):
            raise ValueError
    except (InvalidOperation, ValueError, OverflowError):
        raise HttpError(400, "price must be a finite decimal") from None

    raw_added = args.get("added")
    if not isinstance(raw_added, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}", raw_added
    ):
        raise HttpError(400, "added must be a date in YYYY-MM-DD format")
    try:
        added = date.fromisoformat(raw_added)
    except ValueError:
        raise HttpError(400, "added must be a valid date") from None

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        with connection:
            cursor = connection.execute(
                "INSERT INTO products (title, price, added) VALUES (?, ?, ?)",
                (title, str(price), added.isoformat()),
            )
            product_id = cursor.lastrowid
    finally:
        connection.close()

    return {"id": product_id}
