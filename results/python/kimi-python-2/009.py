import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if not isinstance(args, dict) or "shipment_id" not in args:
        raise HttpError(400, "Missing mandatory argument: shipment_id")

    shipment_id = args["shipment_id"]
    if isinstance(shipment_id, bool) or not isinstance(shipment_id, int):
        raise HttpError(400, "Invalid argument: shipment_id must be a long integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT product_id, batch_no, qty "
            "FROM shipment_lines "
            "WHERE shipment_id = ? "
            "ORDER BY product_id ASC, batch_no ASC",
            (shipment_id,),
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    return [
        {"product_id": product_id, "batch_no": batch_no, "qty": qty}
        for product_id, batch_no, qty in rows
    ]
