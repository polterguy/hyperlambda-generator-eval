import math
import sqlite3
from contextlib import closing
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    if type(product) is not int or not -(2**63) <= product < 2**63:
        raise HttpError(400, "product must be an integer in the SQLite integer range")

    raw_percent = args.get("percent")
    if type(raw_percent) not in (int, float, str):
        raise HttpError(400, "percent must be a finite decimal")
    try:
        decimal_percent = Decimal(str(raw_percent))
        percent = float(decimal_percent)
    except (InvalidOperation, ValueError, OverflowError):
        raise HttpError(400, "percent must be a finite decimal") from None
    if not decimal_percent.is_finite() or not math.isfinite(percent):
        raise HttpError(400, "percent must be a finite decimal in the supported range")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        conn.execute("BEGIN IMMEDIATE")
        with conn:
            result = conn.execute(
                """
                UPDATE products
                SET price = price + price * (? / 100.0)
                WHERE product_id = ?
                """,
                (percent, product),
            )
            if result.rowcount == 0:
                raise HttpError(404, "Product not found")

            (price,) = conn.execute(
                "SELECT price FROM products WHERE product_id = ?",
                (product,),
            ).fetchone()

            if price > 100:
                conn.rollback()
                return {"updated": False}
            if not math.isfinite(price):
                raise HttpError(422, "The resulting price is outside the supported range")

        return {"updated": True, "price": price}
