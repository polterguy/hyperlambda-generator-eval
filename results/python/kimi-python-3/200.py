import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "invoiceLineId" not in args:
        raise HttpError(400, "Missing required argument: invoiceLineId")

    invoice_line_id = args["invoiceLineId"]
    if isinstance(invoice_line_id, bool) or not isinstance(invoice_line_id, int):
        # Accept integer-like strings as well
        if isinstance(invoice_line_id, str) and invoice_line_id.strip().lstrip("-").isdigit():
            invoice_line_id = int(invoice_line_id.strip())
        else:
            raise HttpError(400, "Argument invoiceLineId must be an integer")

    conn = sqlite3.connect(db_path("chinook"))
    try:
        cursor = conn.execute(
            'DELETE FROM "InvoiceLine" WHERE "InvoiceLineId" = ?',
            (invoice_line_id,),
        )
        deleted = cursor.rowcount
        conn.commit()
    finally:
        conn.close()

    return {"deleted": deleted}
