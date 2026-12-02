import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    country = args.get("country")
    if not isinstance(country, str):
        raise HttpError(400, "'country' is required and must be a string")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        rows = connection.execute(
            """
            SELECT name, rating
            FROM suppliers
            WHERE country = ?
            ORDER BY rating DESC
            """,
            (country,),
        )
        return [{"name": name, "rating": rating} for name, rating in rows]
