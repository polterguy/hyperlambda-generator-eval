import sqlite3

from runtime import HttpError, db_path, log


def _as_long(value, name):
    """Validate and convert an argument to a long integer."""
    if isinstance(value, bool):
        raise HttpError(400, "Argument '%s' must be a long integer" % name)
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            raise HttpError(400, "Argument '%s' must be a long integer" % name)
    raise HttpError(400, "Argument '%s' must be a long integer" % name)


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Expected a JSON object of arguments")

    # Validate the three mandatory key arguments.
    key_names = ("shipment_id", "product_id", "batch_no")
    keys = {}
    for name in key_names:
        if name not in args or args[name] is None:
            raise HttpError(400, "Missing mandatory argument '%s'" % name)
        keys[name] = _as_long(args[name], name)

    columns = list(key_names)
    values = [keys[name] for name in key_names]

    # Optional long argument.
    if "qty" in args and args["qty"] is not None:
        columns.append("qty")
        values.append(_as_long(args["qty"], "qty"))

    sql = "INSERT INTO shipment_lines (%s) VALUES (%s)" % (
        ", ".join(columns),
        ", ".join("?" for _ in columns),
    )

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute(sql, values)
        conn.commit()
    except sqlite3.Error as exc:
        conn.rollback()
        log("error", "failed to insert shipment line", error=str(exc))
        raise HttpError(500, "Failed to insert shipment line")
    finally:
        conn.close()

    log("info", "inserted shipment line", **keys)

    return {
        "shipment_id": keys["shipment_id"],
        "product_id": keys["product_id"],
        "batch_no": keys["batch_no"],
    }
