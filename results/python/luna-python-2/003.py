from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    pattern = args.get("pattern")
    if not isinstance(pattern, str):
        raise HttpError(400, '"pattern" must be a string')

    with sqlite3.connect(db_path("generator_eval")) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT product_id, title
            FROM products
            WHERE title LIKE ?
            ORDER BY product_id ASC
            """,
            (pattern,),
        ).fetchall()

    return [dict(row) for row in rows]
