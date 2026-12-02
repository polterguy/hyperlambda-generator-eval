import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    title = args.get("title")
    if not isinstance(title, str) or title == "":
        raise HttpError(400, "mandatory argument 'title' must be a string")

    if "price" not in args:
        raise HttpError(400, "mandatory argument 'price' is missing")
    price = args["price"]
    if isinstance(price, bool) or not isinstance(price, (int, float, str)):
        raise HttpError(400, "mandatory argument 'price' must be a decimal")
    try:
        price = Decimal(str(price))
    except InvalidOperation:
        raise HttpError(400, "mandatory argument 'price' must be a decimal")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        # SQLite-specific transaction context manager: commits on success,
        # rolls back on error.
        with conn:
            # SQLite-specific qmark parameter slots.
            cur = conn.execute(
                "INSERT INTO products (title, price) VALUES (?, ?)",
                (title, float(price)),
            )
        return cur.lastrowid
    finally:
        conn.close()
