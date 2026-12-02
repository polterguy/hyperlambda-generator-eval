import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    minimum = args.get("minInvoices")
    if type(minimum) is not int:
        raise HttpError(400, "minInvoices must be an integer")

    # SQLite row counts are signed 64-bit integers.
    if minimum > 2**63 - 1:
        return []

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT BillingCountry,
                   COUNT(*) AS invoices,
                   SUM(Total) AS total
            FROM Invoice
            GROUP BY BillingCountry
            HAVING COUNT(*) >= ?
            ORDER BY total DESC
            """,
            (max(0, minimum),),
        )
        return [dict(row) for row in rows]
