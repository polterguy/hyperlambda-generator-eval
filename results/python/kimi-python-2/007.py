import sqlite3

from runtime import HttpError, path, virtual, db_path, log


def _as_long(name, value):
    """Validate that an argument is an integer ('long') value."""
    if isinstance(value, bool):
        raise HttpError(400, f"Argument '{name}' must be an integer")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if value.is_integer():
            return int(value)
        raise HttpError(400, f"Argument '{name}' must be an integer")
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            raise HttpError(400, f"Argument '{name}' must be an integer")
    raise HttpError(400, f"Argument '{name}' must be an integer")


def handle(args, request, response):
    # Validate the three mandatory key arguments.
    key_values = {}
    for name in ("shipment_id", "product_id", "batch_no"):
        if name not in args or args[name] is None:
            raise HttpError(400, f"Missing mandatory argument '{name}'")
        key_values[name] = _as_long(name, args[name])

    # Optional 'qty' long argument.
    qty = None
    if "qty" in args and args["qty"] is not None:
        qty = _as_long("qty", args["qty"])

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.cursor()
        if qty is None:
            cur.execute(
                "INSERT INTO shipment_lines (shipment_id, product_id, batch_no) "
                "VALUES (?, ?, ?)",
                (
                    key_values["shipment_id"],
                    key_values["product_id"],
                    key_values["batch_no"],
                ),
            )
        else:
            cur.execute(
                "INSERT INTO shipment_lines (shipment_id, product_id, batch_no, qty) "
                "VALUES (?, ?, ?, ?)",
                (
                    key_values["shipment_id"],
                    key_values["product_id"],
                    key_values["batch_no"],
                    qty,
                ),
            )
        conn.commit()
    except sqlite3.Error as exc:
        conn.rollback()
        log("error", "Failed to insert shipment line", error=str(exc))
        raise HttpError(500, "Failed to insert shipment line")
    finally:
        conn.close()

    return {
        "shipment_id": key_values["shipment_id"],
        "product_id": key_values["product_id"],
        "batch_no": key_values["batch_no"],
    }
