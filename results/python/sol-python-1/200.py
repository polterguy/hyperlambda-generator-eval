import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    invoice_line_id = args.get("invoiceLineId")
    if type(invoice_line_id) is not int:
        raise HttpError(400, "invoiceLineId is required and must be an integer.")

    if not -(2**63) <= invoice_line_id < 2**63:
        return {"deleted": 0}

    with closing(sqlite3.connect(db_path("chinook"))) as connection:
        with connection:
            cursor = connection.execute(
                "DELETE FROM InvoiceLine WHERE InvoiceLineId = ?",
                (invoice_line_id,),
            )
            deleted = cursor.rowcount

    return {"deleted": deleted}
