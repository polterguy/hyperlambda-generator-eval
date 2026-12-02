import sqlite3

from runtime import HttpError, db_path, log


def handle(args, request, response):
    # Validate that the mandatory "po_id" argument was supplied.
    if "po_id" not in args or args["po_id"] is None:
        raise HttpError(400, "Missing mandatory argument: po_id")

    po_id = args["po_id"]

    # Validate that po_id is a long (integer) value.
    if isinstance(po_id, bool):
        raise HttpError(400, "Invalid argument: po_id must be a long integer")
    if isinstance(po_id, str):
        text = po_id.strip()
        if text.lstrip("+-").isdigit():
            po_id = int(text)
        else:
            raise HttpError(400, "Invalid argument: po_id must be a long integer")
    elif not isinstance(po_id, int):
        raise HttpError(400, "Invalid argument: po_id must be a long integer")

    # Connect to the generator_eval database and delete the matching row.
    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "DELETE FROM purchase_orders WHERE po_id = ?",
            (po_id,),
        )
        affected = cursor.rowcount
        conn.commit()
    except sqlite3.Error as exc:
        conn.rollback()
        log("error", "Failed to delete purchase order", po_id=po_id, error=str(exc))
        raise
    finally:
        conn.close()

    log("info", "Deleted purchase order", po_id=po_id, affected=affected)

    return {"affected": affected}
