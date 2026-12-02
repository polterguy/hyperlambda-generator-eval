import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    product_id = args.get("product_id")
    title = args.get("title")

    if isinstance(product_id, bool) or not isinstance(product_id, int):
        raise HttpError(400, "product_id must be an integer")
    if not -(2**63) <= product_id < 2**63:
        raise HttpError(400, "product_id is out of range")
    if not isinstance(title, str):
        raise HttpError(400, "title must be a string")

    with sqlite3.connect(db_path("generator_eval")) as connection:
        cursor = connection.execute(
            "UPDATE products SET title = ? WHERE product_id = ?",
            (title, product_id),
        )
        affected = cursor.rowcount

    return {"affected": affected}
