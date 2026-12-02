from decimal import Decimal, InvalidOperation
import math
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    if isinstance(product, bool) or not isinstance(product, int):
        raise HttpError(400, "product must be an integer")

    raw_percent = args.get("percent")
    if raw_percent is None or isinstance(raw_percent, bool):
        raise HttpError(400, "percent must be a decimal")
    try:
        percent = Decimal(str(raw_percent))
        if not percent.is_finite():
            raise InvalidOperation
        percent_value = float(percent)
        if not math.isfinite(percent_value):
            raise InvalidOperation
    except (InvalidOperation, ValueError, TypeError, OverflowError):
        raise HttpError(400, "percent must be a decimal")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN")
        cursor = conn.execute(
            "UPDATE products SET price = price * (1 + ? / 100.0) WHERE product_id = ?",
            (percent_value, product),
        )
        if cursor.rowcount == 0:
            conn.rollback()
            raise HttpError(404, "product not found")

        row = conn.execute(
            "SELECT price FROM products WHERE product_id = ?", (product,)
        ).fetchone()
        if row is None:
            conn.rollback()
            raise HttpError(404, "product not found")

        price = row[0]
        if price > 100:
            conn.rollback()
            return {"updated": False}

        conn.commit()
        return {"updated": True, "price": price}
    except Exception:
        if conn.in_transaction:
            conn.rollback()
        raise
    finally:
        conn.close()
