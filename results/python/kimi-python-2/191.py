import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    country = args.get("country")
    if country is None or not isinstance(country, str) or not country:
        raise HttpError(400, "Missing or invalid mandatory argument: country")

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
            "CustomerId": customer_id,
            "FirstName": first_name,
            "LastName": last_name,
            "Email": email,
        }
        for customer_id, first_name, last_name, email in rows
    ]
