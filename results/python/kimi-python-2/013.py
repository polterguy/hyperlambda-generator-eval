import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "shipment_id" not in args:
        raise HttpError(400, "missing required argument: shipment_id")

    shipment_id = args["shipment_id"]
    if isinstance(shipment_id, bool):
        raise HttpError(400, "shipment_id must be an integer")
    if isinstance(shipment_id, float) and not shipment_id.is_integer():
        raise HttpError(400, "shipment_id must be an integer")
    try:
        shipment_id = int(shipment_id)
    except (TypeError, ValueError):
        raise HttpError(400, "shipment_id must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "SELECT AVG(qty) FROM shipment_lines WHERE shipment_id = ?",
            (shipment_id,),
        )
        row = cur.fetchone()
    finally:
        conn.close()

    avg = row[0] if row else None
    average = None if avg is None else int(round(avg))

    return {"average": average}
