import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    # Validate the mandatory "title" string argument.
    title = args.get("title")
    if title is None:
        raise HttpError(400, "Missing mandatory argument: title")
    if not isinstance(title, str):
        raise HttpError(400, "Argument 'title' must be a string")

    # Validate the mandatory "price" decimal argument.
    price_raw = args.get("price")
    if price_raw is None:
        raise HttpError(400, "Missing mandatory argument: price")
    if isinstance(price_raw, bool):
        raise HttpError(400, "Argument 'price' must be a decimal")
    try:
        price = Decimal(str(price_raw))
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "Argument 'price' must be a decimal")
    if not price.is_finite():
        raise HttpError(400, "Argument 'price' must be a finite decimal")

    # Connect to the SQLite "generator_eval" database and insert the row
    # inside a transaction (the sqlite3 connection context manager handles
    # BEGIN/COMMIT/ROLLBACK), using SQLite's qmark parameter slots.
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            cursor = conn.execute(
                "INSERT INTO products (title, price) VALUES (?, ?)",
                (title, str(price)),
            )
        row_id = cursor.lastrowid
    finally:
        conn.close()

    return row_id
