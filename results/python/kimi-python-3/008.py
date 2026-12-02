import sqlite3

from runtime import HttpError, db_path, log

REQUIRED_LONG_ARGS = ("shipment_id", "product_id", "batch_no")


def _require_long(args, name):
    if name not in args or args[name] is None:
        raise HttpError(400, f"Missing mandatory argument: {name}")
    value = args[name]
    if isinstance(value, bool):
        raise HttpError(400, f"Argument {name} must be a long integer")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if value.is_integer():
            return int(value)
        raise HttpError(400, f"Argument {name} must be a long integer")
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            raise HttpError(400, f"Argument {name} must be a long integer")
    raise HttpError(400, f"Argument {name} must be a long integer")


def handle(args, request, response):
    keys = {name: _require_long(args, name) for name in REQUIRED_LONG_ARGS}

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "DELETE FROM shipment_lines "
            "WHERE shipment_id = ? AND product_id = ? AND batch_no = ?",
            (keys["shipment_id"], keys["product_id"], keys["batch_no"]),
        )
        conn.commit()
        affected = cursor.rowcount
    finally:
        conn.close()

    log(
        "info",
        "Deleted shipment_lines rows",
        shipment_id=keys["shipment_id"],
        product_id=keys["product_id"],
        batch_no=keys["batch_no"],
        affected=affected,
    )
    return {"affected": affected}
