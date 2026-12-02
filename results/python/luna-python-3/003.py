import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    pattern = args.get("pattern")
    if not isinstance(pattern, str):
        raise HttpError(400, "pattern must be a string")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        rows = conn.execute(
            """
            SELECT product_id, title
            FROM products
            WHERE title LIKE ?
            ORDER BY product_id ASC
            """,
            (pattern,),
        ).fetchall()

    return [{"product_id": row[0], "title": row[1]} for row in rows]
