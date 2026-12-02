import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    pattern = args.get("pattern")
    if pattern is None:
        raise HttpError(400, "Missing mandatory argument: 'pattern'.")
    if not isinstance(pattern, str):
        raise HttpError(400, "Invalid argument: 'pattern' must be a string.")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT product_id, title FROM products "
            "WHERE title LIKE ? ORDER BY product_id ASC",
            (pattern,),
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [{"product_id": product_id, "title": title} for product_id, title in rows]
