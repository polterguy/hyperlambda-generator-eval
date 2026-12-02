import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "product_id" not in args:
        raise HttpError(400, "Missing required argument: product_id")
    if "title" not in args:
        raise HttpError(400, "Missing required argument: title")

    product_id = args["product_id"]
    if isinstance(product_id, bool):
        raise HttpError(400, "Invalid argument: product_id must be a long")
    if isinstance(product_id, float):
        if not product_id.is_integer():
            raise HttpError(400, "Invalid argument: product_id must be a long")
        product_id = int(product_id)
    elif not isinstance(product_id, int):
        try:
            product_id = int(str(product_id), 10)
        except (TypeError, ValueError):
            raise HttpError(400, "Invalid argument: product_id must be a long")

    title = args["title"]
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
