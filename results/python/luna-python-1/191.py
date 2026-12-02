from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    country = args.get("country")
    if not isinstance(country, str):
        raise HttpError(400, "country must be a string")

    with sqlite3.connect(db_path("chinook")) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT CustomerId, FirstName, LastName, Email
            FROM Customer
            WHERE Country = ?
            """,
            (country,),
        ).fetchall()

    return [dict(row) for row in rows]
