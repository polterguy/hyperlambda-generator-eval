import re
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "shipment_id" not in args:
        raise HttpError(400, "Missing required argument: shipment_id")

    value = args["shipment_id"]
    if isinstance(value, bool):
        raise HttpError(400, "shipment_id must be a long integer")

    if isinstance(value, int):
        shipment_id = value
    elif isinstance(value, str) and re.fullmatch(r"[+-]?\d+", value):
        shipment_id = int(value)
    else:
        raise HttpError(400, "shipment_id must be a long integer")

    if not -(2**63) <= shipment_id < 2**63:
        raise HttpError(400, "shipment_id is outside the long integer range")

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
