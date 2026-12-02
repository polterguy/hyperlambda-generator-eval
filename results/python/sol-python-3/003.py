import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    pattern = args.get("pattern")
    if not isinstance(pattern, str):
        raise HttpError(400, "pattern is required and must be a string")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        rows = connection.execute(
            """
            SELECT product_id, title
            FROM products
            WHERE title LIKE ?
            ORDER BY product_id ASC
            """,
            (pattern,),
        )
        return [
            {"product_id": product_id, "title": title}
            for product_id, title in rows
        ]
