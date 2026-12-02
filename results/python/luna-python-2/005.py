import math
import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if "product_id" not in args:
        raise HttpError(400, "product_id is required")

    product_id = args["product_id"]
    if isinstance(product_id, bool) or not isinstance(product_id, int):
        raise HttpError(400, "product_id must be an integer")

    updates = {}

    if "title" in args:
        if not isinstance(args["title"], str):
            raise HttpError(400, "title must be a string")
        updates["title"] = args["title"]

    if "price" in args:
        value = args["price"]
        if isinstance(value, bool) or not isinstance(value, (int, float, str)):
            raise HttpError(400, "price must be a decimal")
        try:
            price = Decimal(str(value))
        except (InvalidOperation, ValueError):
            raise HttpError(400, "price must be a decimal")
        if not price.is_finite():
            raise HttpError(400, "price must be a finite decimal")
        price_float = float(price)
        if not math.isfinite(price_float):
            raise HttpError(400, "price is out of range")
        updates["price"] = price_float

    if not updates:
        return {"affected": 0}

    assignments = ", ".join(f"{column} = ?" for column in updates)
    values = list(updates.values()) + [product_id]

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            f"UPDATE products SET {assignments} WHERE product_id = ?",
            values,
        )
        affected = cursor.rowcount

    return {"affected": affected}
