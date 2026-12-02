import sqlite3
from contextlib import closing

from runtime import HttpError, db_path


def _read_long(args, name):
    if name not in args:
        raise HttpError(400, f"Missing argument: {name}")
    value = args[name]
    if type(value) is not int or not -(2**63) <= value < 2**63:
        raise HttpError(400, f"{name} must be a signed 64-bit integer")
    return value


def handle(args, request, response):
    keys = {
        name: _read_long(args, name)
        for name in ("shipment_id", "product_id", "batch_no")
    }
    params = tuple(keys.values())

    if "qty" in args:
        params += (_read_long(args, "qty"),)
        sql = """
            INSERT INTO shipment_lines (shipment_id, product_id, batch_no, qty)
            VALUES (?, ?, ?, ?)
        """
    else:
        sql = """
            INSERT INTO shipment_lines (shipment_id, product_id, batch_no)
            VALUES (?, ?, ?)
        """

    try:
        with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
            with conn:
                conn.execute(sql, params)
    except sqlite3.IntegrityError as exc:
        raise HttpError(409, "The shipment line violates a database constraint") from exc

    return keys
