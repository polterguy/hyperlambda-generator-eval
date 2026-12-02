import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if not isinstance(args, dict) or "shipment_id" not in args:
        raise HttpError(400, "Missing required argument: shipment_id")

    shipment_id = args["shipment_id"]
    if isinstance(shipment_id, bool) or not isinstance(shipment_id, int):
        raise HttpError(400, "Argument 'shipment_id' must be a long (integer) value")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            """
            SELECT product_id, batch_no, qty
            FROM shipment_lines
            WHERE shipment_id = ?
            ORDER BY product_id ASC, batch_no ASC
            """,
            (shipment_id,),
        )
        result = [
            {"product_id": row[0], "batch_no": row[1], "qty": row[2]}
            for row in cursor.fetchall()
        ]
    finally:
        conn.close()

    return result
