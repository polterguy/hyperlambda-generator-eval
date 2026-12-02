import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    country = args.get("country")
    if not isinstance(country, str):
        raise HttpError(400, "country is required and must be a string")

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT CustomerId, FirstName, LastName, Email
            FROM Customer
            WHERE Country = ?
            ORDER BY CustomerId
            """,
            (country,),
        )
        return [dict(row) for row in rows]
