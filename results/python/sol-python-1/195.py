import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    country = args.get("billingCountry")
    if not isinstance(country, str):
        raise HttpError(400, "billingCountry is required and must be a string")

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        (total,) = connection.execute(
            'SELECT COALESCE(SUM("Total"), 0) FROM "Invoice" '
            'WHERE "BillingCountry" = ?',
            (country,),
        ).fetchone()

    return {"total": total}
