import math
import sqlite3
from contextlib import closing
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    product_id = args.get("product_id")
    if type(product_id) is not int or not -(2**63) <= product_id < 2**63:
        raise HttpError(400, "product_id is required and must be a signed 64-bit integer")

    assignments = []
    values = []

    if "title" in args:
        title = args["title"]
        if not isinstance(title, str):
            raise HttpError(400, "title must be a string")
        assignments.append("title = ?")
        values.append(title)

    if "price" in args:
        raw_price = args["price"]
        if type(raw_price) not in (int, float, str):
            raise HttpError(400, "price must be a finite decimal")
        try:
            price = Decimal(str(raw_price))
            if not price.is_finite() or not math.isfinite(float(price)):
                raise ValueError
        except (InvalidOperation, OverflowError, ValueError):
            raise HttpError(400, "price must be a finite decimal within SQLite's numeric range")
        assignments.append("price = ?")
        values.append(str(price))

    if not assignments:
        return {"affected": 0}

    values.append(product_id)
    sql = f"UPDATE products SET {', '.join(assignments)} WHERE product_id = ?"
    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            affected = connection.execute(sql, values).rowcount

    return {"affected": affected}
