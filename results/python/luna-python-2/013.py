import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    shipment_id = args.get("shipment_id")
    if isinstance(shipment_id, bool) or not isinstance(shipment_id, int):
        raise HttpError(400, "shipment_id must be an integer")

    try:
        with sqlite3.connect(db_path("generator_eval")) as conn:
            row = conn.execute(
                "SELECT CAST(AVG(qty) AS INTEGER) "
                "FROM shipment_lines WHERE shipment_id = ?",
                (shipment_id,),
            ).fetchone()
    except OverflowError:
        raise HttpError(400, "shipment_id is out of range")

    return {"average": row[0]}
