import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    shipment_id = args.get("shipment_id")
    if type(shipment_id) is not int or not -(2**63) <= shipment_id < 2**63:
        raise HttpError(400, "shipment_id must be a signed 64-bit integer")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            """
            SELECT product_id, batch_no, qty
            FROM shipment_lines
            WHERE shipment_id = ?
            ORDER BY product_id ASC, batch_no ASC
            """,
            (shipment_id,),
        )
        return [dict(row) for row in rows]
