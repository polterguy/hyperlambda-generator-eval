import sqlite3
from decimal import Decimal, ROUND_HALF_UP

from runtime import HttpError, db_path


def handle(args, request, response):
    shipment_id = args.get("shipment_id")

    if shipment_id is None:
        raise HttpError(400, "Missing required argument: shipment_id")
    if isinstance(shipment_id, bool):
        raise HttpError(400, "Invalid argument: shipment_id must be an integer")
    if not isinstance(shipment_id, int):
        try:
            shipment_id = int(shipment_id)
        except (TypeError, ValueError):
            raise HttpError(400, "Invalid argument: shipment_id must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT AVG(qty) FROM shipment_lines WHERE shipment_id = ?",
            (shipment_id,),
        )
        row = cursor.fetchone()
    finally:
        conn.close()

    avg = row[0] if row else None
    if avg is None:
        return {"average": None}

    whole = int(Decimal(str(avg)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    return {"average": whole}
