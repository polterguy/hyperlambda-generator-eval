import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def handle(args, request, response):
    keys = ("shipment_id", "product_id", "batch_no")
    values = []

    for key in keys:
        if key not in args:
            raise HttpError(400, f"Missing required argument: {key}")
        value = args[key]
        if type(value) is not int or not -(2**63) <= value < 2**63:
            raise HttpError(400, f"{key} must be a signed 64-bit integer")
        values.append(value)

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            cursor = connection.execute(
                """
                DELETE FROM shipment_lines
                WHERE shipment_id = ? AND product_id = ? AND batch_no = ?
                """,
                values,
            )
            affected = cursor.rowcount

    return {"affected": affected}
