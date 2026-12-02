from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    product_id = args.get("product_id")
    title = args.get("title")

    if not isinstance(product_id, int) or isinstance(product_id, bool):
        raise HttpError(400, "product_id must be an integer")
    if not isinstance(title, str):
        raise HttpError(400, "title must be a string")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "UPDATE products SET title = ? WHERE product_id = ?",
            (title, product_id),
        )
        return {"affected": cursor.rowcount}
