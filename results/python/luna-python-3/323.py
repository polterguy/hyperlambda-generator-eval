import math
import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    title = args.get("title")
    if not isinstance(title, str):
        raise HttpError(400, "title must be a string")

    price_value = args.get("price")
    if isinstance(price_value, bool) or not isinstance(price_value, (int, float)):
        raise HttpError(400, "price must be a decimal")

    try:
        price = Decimal(str(price_value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "price must be a decimal")

    if not price.is_finite() or not math.isfinite(float(price)):
        raise HttpError(400, "price must be a finite decimal")

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        connection.execute("BEGIN")
        cursor = connection.execute(
            "INSERT INTO products (title, price) VALUES (?, ?)",
            (title, float(price)),
        )
        row_id = cursor.lastrowid
        connection.commit()
        return row_id
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
