import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    min_invoices = args.get("minInvoices")
    if type(min_invoices) is not int:
        raise HttpError(400, "minInvoices must be an integer.")

    if min_invoices > 2**63 - 1:
        return []

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT BillingCountry, COUNT(*) AS invoices, SUM(Total) AS total
            FROM Invoice
            GROUP BY BillingCountry
            HAVING COUNT(*) >= ?
            ORDER BY total DESC
            """,
            (max(0, min_invoices),),
        )
        return [dict(row) for row in rows]
