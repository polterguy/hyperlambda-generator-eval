import sqlite3
from runtime import HttpError, db_path


def handle(args, request, response):
    billing_country = args.get("billingCountry")
    if billing_country is None:
        raise HttpError(400, "Missing required argument: billingCountry")
    if not isinstance(billing_country, str):
        raise HttpError(400, "Argument billingCountry must be a string")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            'SELECT SUM("Total") FROM "Invoice" WHERE "BillingCountry" = ?',
            (billing_country,),
        )
        total = cursor.fetchone()[0]
    finally:
        conn.close()

    return {"total": total if total is not None else 0}
