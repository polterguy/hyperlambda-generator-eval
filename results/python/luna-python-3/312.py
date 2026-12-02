import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    country = args.get("country")
    if not isinstance(country, str):
        raise HttpError(400, "country must be a string")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT name, rating
            FROM suppliers
            WHERE country = ?
            ORDER BY rating DESC
            """,
            (country,),
        ).fetchall()

    return [{"name": row["name"], "rating": row["rating"]} for row in rows]
