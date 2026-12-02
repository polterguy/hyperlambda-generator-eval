import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    shipment_id = args.get("shipment_id")
    if type(shipment_id) is not int or not -(2**63) <= shipment_id < 2**63:
        raise HttpError(400, "shipment_id must be a signed 64-bit integer")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        (average,) = conn.execute(
            """
            SELECT CAST(ROUND(AVG(qty)) AS INTEGER)
            FROM shipment_lines
            WHERE shipment_id = ?
            """,
            (shipment_id,),
        ).fetchone()

    return {"average": average}
