import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    billing_country = args.get("billingCountry")
    if not isinstance(billing_country, str):
        raise HttpError(400, "billingCountry must be a string")

    with sqlite3.connect(db_path("chinook")) as conn:
        row = conn.execute(
            """
            SELECT COALESCE(SUM("Total"), 0)
            FROM "Invoice"
            WHERE "BillingCountry" = ?
            """,
            (billing_country,),
        ).fetchone()

    return {"total": row[0]}
