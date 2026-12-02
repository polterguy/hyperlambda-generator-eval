import math
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "product_id" not in args:
        raise HttpError(400, "product_id is required")

    product_id = args["product_id"]
    if isinstance(product_id, bool) or not isinstance(product_id, int):
        raise HttpError(400, "product_id must be an integer")

    updates = {}

    if "title" in args:
        title = args["title"]
        if not isinstance(title, str):
            raise HttpError(400, "title must be a string")
        updates["title"] = title

    if "price" in args:
        price = args["price"]
        if isinstance(price, bool) or not isinstance(price, (int, float)):
            raise HttpError(400, "price must be a decimal number")
        price = float(price)
        if not math.isfinite(price):
            raise HttpError(400, "price must be a finite decimal number")
        updates["price"] = price

    if not updates:
        return {"affected": 0}

    columns = ", ".join(f"{column} = ?" for column in updates)
    values = list(updates.values())
    values.append(product_id)

    with sqlite3.connect(db_path("generator_eval")) as connection:
        cursor = connection.execute(
            f"UPDATE products SET {columns} WHERE product_id = ?",
            values,
        )
        affected = cursor.rowcount

    return {"affected": affected}
