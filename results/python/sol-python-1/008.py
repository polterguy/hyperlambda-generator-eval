import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    values = []
    for name in ("shipment_id", "product_id", "batch_no"):
        if name not in args:
            raise HttpError(400, f"Missing required argument: {name}")
        value = args[name]
        if type(value) is not int or not -(1 << 63) <= value < (1 << 63):
            raise HttpError(400, f"{name} must be a signed 64-bit integer")
        values.append(value)

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            cursor = conn.execute(
                """
                DELETE FROM shipment_lines
                WHERE shipment_id = ? AND product_id = ? AND batch_no = ?
                """,
                values,
            )
            affected = cursor.rowcount

    return {"affected": affected}
