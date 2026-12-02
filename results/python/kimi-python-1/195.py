import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    billing_country = args.get("billingCountry")
    if not isinstance(billing_country, str) or not billing_country:
        raise HttpError(400, 'missing or invalid argument: "billingCountry"')

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            'SELECT COALESCE(SUM("Total"), 0) FROM "Invoice" WHERE "BillingCountry" = ?',
            (billing_country,),
        )
        total = cursor.fetchone()[0]
    finally:
        conn.close()

    return {"total": total}
