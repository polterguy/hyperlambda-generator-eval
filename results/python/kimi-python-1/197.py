import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if not isinstance(args, dict) or "minInvoices" not in args:
        raise HttpError(400, "Missing required argument: minInvoices")

    min_invoices = args["minInvoices"]
    if isinstance(min_invoices, bool):
        raise HttpError(400, "Argument minInvoices must be an integer")
    if isinstance(min_invoices, float) and min_invoices.is_integer():
        min_invoices = int(min_invoices)
    elif isinstance(min_invoices, str):
        try:
            min_invoices = int(min_invoices.strip())
        except ValueError:
            raise HttpError(400, "Argument minInvoices must be an integer")
    if not isinstance(min_invoices, int):
        raise HttpError(400, "Argument minInvoices must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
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
    finally:
        conn.close()

    return [
        {"BillingCountry": country, "invoices": invoices, "total": total}
        for country, invoices, total in rows
    ]
