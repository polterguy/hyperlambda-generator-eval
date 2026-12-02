import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    country = args.get("country")
    if not isinstance(country, str):
        raise HttpError(400, "country must be a string")

    with sqlite3.connect(db_path("chinook")) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT CustomerId, FirstName, LastName, Email
            FROM Customer
            WHERE Country = ?
            """,
            (country,),
        ).fetchall()

    return [dict(row) for row in rows]
