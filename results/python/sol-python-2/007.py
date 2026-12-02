import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def _read_long(args, name):
    if name not in args:
        raise HttpError(400, f"Missing required argument: {name}")
    value = args[name]
    if type(value) is not int or not -(2**63) <= value < 2**63:
        raise HttpError(400, f"{name} must be a signed 64-bit integer")
    return value


def handle(args, request, response):
    shipment_id = _read_long(args, "shipment_id")
    product_id = _read_long(args, "product_id")
    batch_no = _read_long(args, "batch_no")
    values = (shipment_id, product_id, batch_no)

    if "qty" in args:
        values += (_read_long(args, "qty"),)
        sql = """
            INSERT INTO shipment_lines (shipment_id, product_id, batch_no, qty)
            VALUES (?, ?, ?, ?)
        """
    else:
        sql = """
            INSERT INTO shipment_lines (shipment_id, product_id, batch_no)
            VALUES (?, ?, ?)
        """

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            conn.execute(sql, values)

    return {
        "shipment_id": shipment_id,
        "product_id": product_id,
        "batch_no": batch_no,
    }
