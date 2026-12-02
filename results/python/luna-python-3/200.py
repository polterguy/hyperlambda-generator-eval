import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    invoice_line_id = args.get("invoiceLineId")
    if type(invoice_line_id) is not int:
        raise HttpError(400, "invoiceLineId must be an integer")

    connection = sqlite3.connect(db_path("chinook"))
    try:
        cursor = connection.execute(
            "DELETE FROM InvoiceLine WHERE InvoiceLineId = ?",
            (invoice_line_id,),
        )
        connection.commit()
        return {"deleted": cursor.rowcount}
    finally:
        connection.close()
