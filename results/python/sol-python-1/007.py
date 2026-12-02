import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def _long(args, name):
    if name not in args:
        raise HttpError(400, f"Missing required argument: {name}")

    value = args[name]
    if type(value) is not int or not -(2**63) <= value < 2**63:
        raise HttpError(400, f"{name} must be a signed 64-bit integer")
    return value


def handle(args, request, response):
    keys = ("shipment_id", "product_id", "batch_no")
    values = tuple(_long(args, name) for name in keys)

    if "qty" in args:
        values += (_long(args, "qty"),)
        sql = (
            "INSERT INTO shipment_lines (shipment_id, product_id, batch_no, qty) "
            "VALUES (?, ?, ?)".replace("?, ?, ?", "?, ?, ?, ?")
        )
    else:
        sql = (
            "INSERT INTO shipment_lines (shipment_id, product_id, batch_no) "
            "VALUES (?, ?, ?)"
        )

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            conn.execute(sql, values)

    return dict(zip(keys, values[:3]))
