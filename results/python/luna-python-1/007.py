import sqlite3

from runtime import HttpError, db_path


_MIN_LONG = -(2**63)
_MAX_LONG = 2**63 - 1


def _long_arg(args, name, required=False):
    if name not in args:
        if required:
            raise HttpError(400, f"Missing required argument: {name}")
        return None

    value = args[name]
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f"Invalid argument: {name} must be an integer")

    if not _MIN_LONG <= value <= _MAX_LONG:
        raise HttpError(400, f"Invalid argument: {name} is outside the long integer range")

    return value


def handle(args, request, response):
    shipment_id = _long_arg(args, "shipment_id", required=True)
    product_id = _long_arg(args, "product_id", required=True)
    batch_no = _long_arg(args, "batch_no", required=True)
    qty = _long_arg(args, "qty")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.execute(
            """
            INSERT INTO shipment_lines (shipment_id, product_id, batch_no, qty)
            VALUES (?, ?, ?, ?)
            """,
            (shipment_id, product_id, batch_no, qty),
        )

    return {
        "shipment_id": shipment_id,
        "product_id": product_id,
        "batch_no": batch_no,
    }
