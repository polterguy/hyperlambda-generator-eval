import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    product_id = args.get("product_id")
    title = args.get("title")

    if product_id is None:
        raise HttpError(400, "Missing required argument: product_id")
    if isinstance(product_id, bool) or not isinstance(product_id, int):
        raise HttpError(400, "Invalid argument: product_id must be a long")

    if title is None:
        raise HttpError(400, "Missing required argument: title")
    if not isinstance(title, str):
        raise HttpError(400, "Invalid argument: title must be a string")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "UPDATE products SET title = ? WHERE product_id = ?",
            (title, product_id),
        )
        affected = cursor.rowcount
        conn.commit()
    finally:
        conn.close()

    return {"affected": affected}
