import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "po_id" not in args or args["po_id"] is None:
        raise HttpError(400, "Missing mandatory argument: po_id")

    po_id = args["po_id"]
    if isinstance(po_id, bool) or not isinstance(po_id, int):
        if isinstance(po_id, str):
            text = po_id.strip()
            if text.lstrip("+-").isdigit():
                po_id = int(text)
            else:
                raise HttpError(400, "Argument 'po_id' must be a long integer")
        else:
            raise HttpError(400, "Argument 'po_id' must be a long integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "DELETE FROM purchase_orders WHERE po_id = ?", (po_id,)
        )
        affected = cursor.rowcount
        conn.commit()
    finally:
        conn.close()

    return {"affected": affected}
