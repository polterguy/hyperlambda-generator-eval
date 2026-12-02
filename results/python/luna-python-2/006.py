from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    if "po_id" not in args or args["po_id"] is None:
        raise HttpError(400, "Missing required argument: po_id")

    value = args["po_id"]
    if isinstance(value, bool):
        raise HttpError(400, "po_id must be an integer")

    try:
        po_id = int(value)
    except (TypeError, ValueError, OverflowError):
        raise HttpError(400, "po_id must be an integer")

    if isinstance(value, float) and not value.is_integer():
        raise HttpError(400, "po_id must be an integer")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            "DELETE FROM purchase_orders WHERE po_id = ?",
            (po_id,),
        )
        affected = cursor.rowcount

    return {"affected": affected}
