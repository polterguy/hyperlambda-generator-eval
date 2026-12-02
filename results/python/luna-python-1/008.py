import re
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    values = {}

    for name in ("shipment_id", "product_id", "batch_no"):
        if name not in args or args[name] is None:
            raise HttpError(400, f"Missing required argument: {name}")

        value = args[name]
        if isinstance(value, bool):
            raise HttpError(400, f"Invalid long argument: {name}")
        if isinstance(value, int):
            number = value
        elif isinstance(value, str) and re.fullmatch(r"[+-]?\d+", value):
            number = int(value)
        else:
            raise HttpError(400, f"Invalid long argument: {name}")

        if not -(2**63) <= number < 2**63:
            raise HttpError(400, f"Invalid long argument: {name}")
        values[name] = number

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            """
            DELETE FROM shipment_lines
            WHERE shipment_id = ? AND product_id = ? AND batch_no = ?
            """,
            (values["shipment_id"], values["product_id"], values["batch_no"]),
        )
        affected = cursor.rowcount

    return {"affected": affected}
