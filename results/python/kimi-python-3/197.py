import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "minInvoices" not in args:
        raise HttpError(400, "Missing required argument: minInvoices")

    min_invoices = args["minInvoices"]
    if isinstance(min_invoices, bool):
        raise HttpError(400, "minInvoices must be an integer")
    if isinstance(min_invoices, str):
        text = min_invoices.strip()
        if text.lstrip("+-").isdigit():
            min_invoices = int(text)
        else:
            raise HttpError(400, "minInvoices must be an integer")
    if not isinstance(min_invoices, int):
        raise HttpError(400, "minInvoices must be an integer")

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
        {"BillingCountry": country, "invoices": invoices, "total": total}
        for country, invoices, total in rows
    ]
