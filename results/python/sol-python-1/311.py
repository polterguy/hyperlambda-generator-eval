import math
import sqlite3
from contextlib import closing
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    product = args.get("product")
    if type(product) is not int or not -(2**63) <= product < 2**63:
        raise HttpError(400, "product must be a signed 64-bit integer")

    raw_percent = args.get("percent")
    if type(raw_percent) not in (int, float, str):
        raise HttpError(400, "percent must be a finite decimal")
    try:
        percent = Decimal(str(raw_percent))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "percent must be a finite decimal") from None
    if not percent.is_finite():
        raise HttpError(400, "percent must be a finite decimal")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            result = conn.execute(
                """
                UPDATE products
                SET price = price + price * (? / 100.0)
                WHERE product_id = ?
                """,
                (str(percent), product),
            )
            if result.rowcount == 0:
                raise HttpError(404, "Product not found")

            (price,) = conn.execute(
                "SELECT price FROM products WHERE product_id = ?",
                (product,),
            ).fetchone()

            if price is not None and price > 100:
                conn.rollback()
                return {"updated": False}
            if price is None or not math.isfinite(price):
                raise HttpError(422, "The resulting price is not a finite number")

        return {"updated": True, "price": price}
