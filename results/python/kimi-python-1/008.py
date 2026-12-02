import sqlite3

from runtime import HttpError, path, virtual, db_path, log

REQUIRED_ARGS = ("shipment_id", "product_id", "batch_no")


def _as_long(name, value):
    """Validate that the supplied argument is a valid long integer."""
    if isinstance(value, bool):
        raise HttpError(400, "argument '{}' must be a long integer".format(name))
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            pass
    raise HttpError(400, "argument '{}' must be a long integer".format(name))


def handle(args, request, response):
    # Validate that every one of the three mandatory key arguments is
    # supplied (and is a valid long) before touching the database.
    values = []
    for name in REQUIRED_ARGS:
        if name not in args or args[name] is None:
            raise HttpError(400, "missing mandatory argument: '{}'".format(name))
        values.append(_as_long(name, args[name]))

    shipment_id, product_id, batch_no = values

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "DELETE FROM shipment_lines "
            "WHERE shipment_id = ? AND product_id = ? AND batch_no = ?",
            (shipment_id, product_id, batch_no),
        )
        conn.commit()
        affected = cursor.rowcount
    finally:
        conn.close()

    log(
        "info",
        "deleted shipment_lines row",
        shipment_id=shipment_id,
        product_id=product_id,
        batch_no=batch_no,
        affected=affected,
    )

    return {"affected": affected}
