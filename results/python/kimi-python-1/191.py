import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    country = args.get("country")
    if country is None or not isinstance(country, str) or country == "":
        raise HttpError(400, "Missing or invalid argument: country")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            'SELECT "CustomerId", "FirstName", "LastName", "Email" '
            'FROM "Customer" WHERE "Country" = ?',
            (country,),
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [
        {
            "CustomerId": row[0],
            "FirstName": row[1],
            "LastName": row[2],
            "Email": row[3],
        }
        for row in rows
    ]
