import sqlite3
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    required = ("shipment_id", "product_id", "batch_no")
    missing = [name for name in required if name not in args or args[name] is None]
    if missing:
        raise HttpError(400, "Missing mandatory argument(s): " + ", ".join(missing))

    shipment_id = args["shipment_id"]
    product_id = args["product_id"]
    batch_no = args["batch_no"]

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "DELETE FROM shipment_lines "
            "WHERE shipment_id = ? AND product_id = ? AND batch_no = ?",
            (shipment_id, product_id, batch_no),
        )
        conn.commit()
        affected = cur.rowcount
    except sqlite3.Error as exc:
        conn.rollback()
        log("error", "Failed to delete shipment_lines row", error=str(exc))
        raise HttpError(500, "Database error while deleting shipment line")
    finally:
        conn.close()

    return {"affected": affected}
