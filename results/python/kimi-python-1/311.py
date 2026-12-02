import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    # Validate mandatory "product" argument (int).
    if "product" not in args or args["product"] is None:
        raise HttpError(400, "missing mandatory argument: product")
    product = args["product"]
    if isinstance(product, bool) or not isinstance(product, int):
        raise HttpError(400, "argument product must be an integer")

    # Validate mandatory "percent" argument (decimal).
    if "percent" not in args or args["percent"] is None:
        raise HttpError(400, "missing mandatory argument: percent")
    percent_raw = args["percent"]
    if isinstance(percent_raw, bool) or not isinstance(percent_raw, (int, float, str)):
        raise HttpError(400, "argument percent must be a decimal number")
    try:
        percent = Decimal(str(percent_raw))
    except InvalidOperation:
        raise HttpError(400, "argument percent must be a decimal number")
    if not percent.is_finite():
        raise HttpError(400, "argument percent must be a finite decimal number")

    factor = float(1 + percent / 100)

    conn = sqlite3.connect(db_path("generator_eval"), isolation_level=None)
    try:
        conn.execute("BEGIN")
        try:
            conn.execute(
                "UPDATE products SET price = price * ? WHERE product_id = ?",
                (factor, product),
            )
            row = conn.execute(
                "SELECT price FROM products WHERE product_id = ?",
                (product,),
            ).fetchone()

            if row is None:
                conn.rollback()
                raise HttpError(404, "product not found")

            new_price = row[0]

            if Decimal(str(new_price)) > 100:
                conn.rollback()
                return {"updated": False}

            conn.commit()
            return {"updated": True, "price": new_price}
        except HttpError:
            raise
        except Exception:
            conn.rollback()
            raise
    finally:
        conn.close()
