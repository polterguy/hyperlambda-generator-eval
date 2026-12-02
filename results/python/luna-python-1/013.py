from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    value = args.get("shipment_id")
    if isinstance(value, bool):
        raise HttpError(400, "shipment_id must be an integer")

    try:
        shipment_id = int(value)
        if isinstance(value, float) and value != shipment_id:
            raise ValueError
        if isinstance(value, str) and str(shipment_id) != value.strip():
            raise ValueError
    except (TypeError, ValueError, OverflowError):
        raise HttpError(400, "shipment_id must be an integer")

    try:
        with sqlite3.connect(db_path("generator_eval")) as conn:
            row = conn.execute(
                """
                SELECT CAST(ROUND(AVG(qty)) AS INTEGER)
                FROM shipment_lines
                WHERE shipment_id = ?
                """,
                (shipment_id,),
            ).fetchone()
    except sqlite3.Error:
        raise

    return {"average": row[0]}
