from decimal import Decimal, InvalidOperation
import math
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "product_id" not in args:
        raise HttpError(400, "product_id is required")

    product_id = args["product_id"]
    if isinstance(product_id, bool) or not isinstance(product_id, int):
        raise HttpError(400, "product_id must be an integer")

    updates = []
    values = []

    if "title" in args:
        title = args["title"]
        if not isinstance(title, str):
            raise HttpError(400, "title must be a string")
        updates.append("title = ?")
        values.append(title)

    if "price" in args:
        price = args["price"]
        if isinstance(price, bool) or not isinstance(price, (int, float)):
            raise HttpError(400, "price must be a decimal number")
        try:
            decimal_price = Decimal(str(price))
        except (InvalidOperation, ValueError):
            raise HttpError(400, "price must be a decimal number")
        if not decimal_price.is_finite():
            raise HttpError(400, "price must be a finite decimal number")
        updates.append("price = ?")
        values.append(float(decimal_price))

    if not updates:
        return {"affected": 0}

    values.append(product_id)
    sql = f"UPDATE products SET {', '.join(updates)} WHERE product_id = ?"

    with sqlite3.connect(db_path("generator_eval")) as connection:
        cursor = connection.execute(sql, values)
        affected = cursor.rowcount

    return {"affected": affected}
