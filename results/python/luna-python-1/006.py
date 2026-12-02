from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    if "po_id" not in args:
        raise HttpError(400, "Missing required argument: po_id")

    po_id = args["po_id"]
    if isinstance(po_id, bool) or not isinstance(po_id, int):
        raise HttpError(400, "po_id must be an integer")
    if not -(2**63) <= po_id <= 2**63 - 1:
        raise HttpError(400, "po_id is outside the valid long range")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "DELETE FROM purchase_orders WHERE po_id = ?",
            (po_id,),
        )
        affected = cursor.rowcount

    return {"affected": affected}
