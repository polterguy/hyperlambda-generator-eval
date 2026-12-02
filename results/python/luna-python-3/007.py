import re
import sqlite3

from runtime import HttpError, db_path


def _long_arg(args, name, required=False):
    if name not in args:
        if required:
            raise HttpError(400, f"Missing required argument: {name}")
        return None

    value = args[name]
    if isinstance(value, bool):
        raise HttpError(400, f"Invalid long argument: {name}")
    if isinstance(value, int):
        return value
    if isinstance(value, str) and re.fullmatch(r"[+-]?\d+", value):
        return int(value)
    raise HttpError(400, f"Invalid long argument: {name}")


def handle(args, request, response):
    shipment_id = _long_arg(args, "shipment_id", required=True)
    product_id = _long_arg(args, "product_id", required=True)
    batch_no = _long_arg(args, "batch_no", required=True)
    qty = _long_arg(args, "qty")

    columns = ["shipment_id", "product_id", "batch_no"]
    values = [shipment_id, product_id, batch_no]
    if qty is not None:
        columns.append("qty")
        values.append(qty)

    placeholders = ", ".join("?" for _ in values)
    column_names = ", ".join(columns)
    sql = f"INSERT INTO shipment_lines ({column_names}) VALUES ({placeholders})"

    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.execute(sql, values)

    return {
        "shipment_id": shipment_id,
        "product_id": product_id,
        "batch_no": batch_no,
    }
