import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    if "po_id" not in args:
        raise HttpError(400, "po_id is required")

    po_id = args["po_id"]
    if type(po_id) is not int or not -(2**63) <= po_id < 2**63:
        raise HttpError(400, "po_id must be a signed 64-bit integer")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            cursor = connection.execute(
                "DELETE FROM purchase_orders WHERE po_id = ?", (po_id,)
            )
            affected = cursor.rowcount

    return {"affected": affected}
