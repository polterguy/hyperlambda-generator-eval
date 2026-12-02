import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    names = ("shipment_id", "product_id", "batch_no")
    values = {}

    for name in names:
        if name not in args or args[name] is None:
            raise HttpError(400, f"Missing required argument: {name}")

        value = args[name]
        if isinstance(value, bool):
            raise HttpError(400, f"Invalid long argument: {name}")
        try:
            parsed = int(value)
        except (TypeError, ValueError, OverflowError):
            raise HttpError(400, f"Invalid long argument: {name}")

        if isinstance(value, float) or not -(2**63) <= parsed < 2**63:
            raise HttpError(400, f"Invalid long argument: {name}")
        if isinstance(value, str) and str(parsed) != value.strip():
            raise HttpError(400, f"Invalid long argument: {name}")

        values[name] = parsed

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
