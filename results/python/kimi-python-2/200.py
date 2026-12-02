import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    invoice_line_id = args.get("invoiceLineId")
    if invoice_line_id is None or isinstance(invoice_line_id, bool) or not isinstance(invoice_line_id, int):
        raise HttpError(400, "Missing or invalid argument: invoiceLineId must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cur = conn.execute(
            "DELETE FROM InvoiceLine WHERE InvoiceLineId = ?",
            (invoice_line_id,),
        )
        conn.commit()
        deleted = cur.rowcount
    finally:
        conn.close()

    return {"deleted": deleted}
