import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    shipment_id = args.get("shipment_id")
    if (
        isinstance(shipment_id, bool)
        or not isinstance(shipment_id, int)
        or not -(2**63) <= shipment_id < 2**63
    ):
        raise HttpError(400, "shipment_id must be a 64-bit integer")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute(
            "SELECT ROUND(AVG(qty)) FROM shipment_lines WHERE shipment_id = ?",
            (shipment_id,),
        ).fetchone()

    return {"average": int(row[0]) if row[0] is not None else None}
