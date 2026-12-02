import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    invoice_line_id = args.get("invoiceLineId")
    if invoice_line_id is None:
        raise HttpError(400, "Missing mandatory argument: invoiceLineId")
    if isinstance(invoice_line_id, bool) or not isinstance(invoice_line_id, int):
        raise HttpError(400, "Argument invoiceLineId must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            "DELETE FROM InvoiceLine WHERE InvoiceLineId = ?",
            (invoice_line_id,),
        )
        conn.commit()
        deleted = cursor.rowcount
    finally:
        conn.close()

    return {"deleted": deleted}
