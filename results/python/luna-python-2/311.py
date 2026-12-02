from decimal import Decimal, InvalidOperation
import math
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "product" not in args or isinstance(args["product"], bool) or not isinstance(args["product"], int):
        raise HttpError(400, "product must be an integer")
    if "percent" not in args or isinstance(args["percent"], bool):
        raise HttpError(400, "percent must be a decimal")

    try:
        percent = Decimal(str(args["percent"]))
        if not percent.is_finite():
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        raise HttpError(400, "percent must be a decimal")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute(
            "UPDATE products SET price = price * (1 + ? / 100.0) WHERE product_id = ?",
            (float(percent), args["product"]),
        )
        row = conn.execute(
            "SELECT price FROM products WHERE product_id = ?",
            (args["product"],),
        ).fetchone()

        if row is None or row[0] is None:
            conn.rollback()
            return {"updated": False}

        try:
            price = Decimal(str(row[0]))
        except InvalidOperation:
            conn.rollback()
            return {"updated": False}

        if price > 100:
            conn.rollback()
            return {"updated": False}

        conn.commit()
        return {"updated": True, "price": float(price)}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
