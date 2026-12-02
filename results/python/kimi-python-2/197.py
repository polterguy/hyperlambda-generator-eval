import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    min_invoices = args.get("minInvoices")
    if min_invoices is None:
        raise HttpError(400, "Missing mandatory argument: minInvoices")
    if isinstance(min_invoices, bool) or not isinstance(min_invoices, int):
        raise HttpError(400, "Argument minInvoices must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            """
            SELECT BillingCountry, COUNT(*) AS invoices, SUM(Total) AS total
            FROM Invoice
            GROUP BY BillingCountry
            HAVING COUNT(*) >= ?
            ORDER BY total DESC
            """,
            (min_invoices,),
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [
        {
            "BillingCountry": billing_country,
            "invoices": invoices,
            "total": total,
        }
        for billing_country, invoices, total in rows
    ]
