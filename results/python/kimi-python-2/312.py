import sqlite3
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    country = args.get("country")
    if country is None:
        raise HttpError(400, "Missing mandatory argument: country")
    if not isinstance(country, str):
        raise HttpError(400, "Argument 'country' must be a string")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT name, rating FROM suppliers WHERE country = ? ORDER BY rating DESC",
            (country,),
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [{"name": name, "rating": rating} for name, rating in rows]
