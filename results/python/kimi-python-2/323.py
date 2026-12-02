import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    title = args.get("title")
    if not isinstance(title, str):
        raise HttpError(400, "mandatory argument 'title' must be a string")

    raw_price = args.get("price")
    if raw_price is None or isinstance(raw_price, bool):
        raise HttpError(400, "mandatory argument 'price' must be a decimal")
    try:
        price = Decimal(str(raw_price))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "mandatory argument 'price' must be a decimal")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        # sqlite3-specific transaction: commits on success, rolls back on error
        with conn:
            cursor = conn.execute(
                "INSERT INTO products (title, price) VALUES (?, ?)",
                (title, float(price)),
            )
        return cursor.lastrowid
    finally:
        conn.close()
