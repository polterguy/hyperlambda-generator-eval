import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    shipment_id = args.get("shipment_id")
    if isinstance(shipment_id, bool) or not isinstance(shipment_id, int):
        raise HttpError(400, "shipment_id must be an integer")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            """
            SELECT product_id, batch_no, qty
            FROM shipment_lines
            WHERE shipment_id = ?
            ORDER BY product_id ASC, batch_no ASC
            """,
            (shipment_id,),
        ).fetchall()

    return [dict(row) for row in rows]
