import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if "title" not in args or not isinstance(args["title"], str):
        raise HttpError(400, "title is required and must be a string")

    if "price" not in args or isinstance(args["price"], bool):
        raise HttpError(400, "price is required and must be a decimal")

    try:
        price = Decimal(str(args["price"]))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "price must be a decimal")

    if not price.is_finite():
        raise HttpError(400, "price must be a finite decimal")

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        connection.execute("BEGIN")
        cursor = connection.execute(
            "INSERT INTO products (title, price) VALUES (?, ?)",
            (args["title"], str(price)),
        )
        row_id = cursor.lastrowid
        connection.commit()
        return row_id
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
