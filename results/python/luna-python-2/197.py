from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    min_invoices = args.get("minInvoices")
    if type(min_invoices) is not int:
        raise HttpError(400, "minInvoices must be an integer")

    with sqlite3.connect(db_path("chinook")) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT BillingCountry, COUNT(*) AS invoices, SUM(Total) AS total
            FROM Invoice
            GROUP BY BillingCountry
            HAVING COUNT(*) >= ?
            ORDER BY total DESC
            """,
            (min_invoices,),
        ).fetchall()

    return [
        {
            "BillingCountry": row["BillingCountry"],
            "invoices": row["invoices"],
            "total": row["total"],
        }
        for row in rows
    ]
