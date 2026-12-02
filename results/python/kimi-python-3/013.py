import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    shipment_id = args.get("shipment_id")
    if shipment_id is None:
        raise HttpError(400, "Missing required argument: shipment_id")
    if isinstance(shipment_id, bool):
        raise HttpError(400, "Invalid argument: shipment_id must be an integer")
    if isinstance(shipment_id, str):
        try:
            shipment_id = int(shipment_id.strip())
        except ValueError:
            raise HttpError(400, "Invalid argument: shipment_id must be an integer")
    if not isinstance(shipment_id, int):
        raise HttpError(400, "Invalid argument: shipment_id must be an integer")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            "SELECT ROUND(AVG(qty)) FROM shipment_lines WHERE shipment_id = ?",
            (shipment_id,),
        ).fetchone()
    finally:
        conn.close()

    average = None
    if row is not None and row[0] is not None:
        average = int(row[0])

    return {"average": average}
