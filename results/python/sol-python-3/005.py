import math
import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    product_id = args.get("product_id")
    if type(product_id) is not int or not -(2**63) <= product_id < 2**63:
        raise HttpError(400, "product_id is required and must be a 64-bit integer")

    assignments = []
    values = []

    if "title" in args:
        title = args["title"]
        if not isinstance(title, str):
            raise HttpError(400, "title must be a string")
        assignments.append("title = ?")
        values.append(title)

    if "price" in args:
        price = args["price"]
        if type(price) not in (int, float) or (
            isinstance(price, float) and not math.isfinite(price)
        ):
            raise HttpError(400, "price must be a finite decimal number")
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
