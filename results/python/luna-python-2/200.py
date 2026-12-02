from runtime import HttpError, db_path


def handle(args, request, response):
    if "invoiceLineId" not in args:
        raise HttpError(400, "invoiceLineId is required")

    invoice_line_id = args["invoiceLineId"]
    if isinstance(invoice_line_id, bool) or not isinstance(invoice_line_id, int):
        raise HttpError(400, "invoiceLineId must be an integer")

    import sqlite3

    with sqlite3.connect(db_path("chinook")) as conn:
        cursor = conn.execute(
            "DELETE FROM InvoiceLine WHERE InvoiceLineId = ?",
            (invoice_line_id,),
        )
        deleted = cursor.rowcount

    return {"deleted": deleted}
