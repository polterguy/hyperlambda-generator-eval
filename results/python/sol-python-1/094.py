import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    product_id = args.get("product_id")
    title = args.get("title")

    if type(product_id) is not int or not -(2**63) <= product_id < 2**63:
        raise HttpError(400, "product_id must be a signed 64-bit integer.")
    if not isinstance(title, str):
        raise HttpError(400, "title must be a string.")
    try:
        title.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "title must contain valid Unicode characters.") from None

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            cursor = connection.execute(
                "UPDATE products SET title = ? WHERE product_id = ?",
                (title, product_id),
            )
            affected = cursor.rowcount

    return {"affected": affected}
