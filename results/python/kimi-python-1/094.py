import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Invalid arguments")

    if "product_id" not in args:
        raise HttpError(400, "Missing mandatory argument: product_id")
    if "title" not in args:
        raise HttpError(400, "Missing mandatory argument: title")

    product_id = args["product_id"]
    if isinstance(product_id, bool) or not isinstance(product_id, int):
        if isinstance(product_id, str):
            try:
                product_id = int(product_id.strip(), 10)
            except ValueError:
                raise HttpError(400, "Argument 'product_id' must be a long")
        else:
            raise HttpError(400, "Argument 'product_id' must be a long")

    title = args["title"]
    if not isinstance(title, str):
        raise HttpError(400, "Argument 'title' must be a string")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "UPDATE products SET title = ? WHERE product_id = ?",
            (title, product_id),
        )
        affected = cursor.rowcount
        conn.commit()
    except sqlite3.Error as exc:
        conn.rollback()
        log("error", "Database update failed", error=str(exc))
        raise HttpError(500, "Database error")
    finally:
        conn.close()

    return {"affected": affected}
