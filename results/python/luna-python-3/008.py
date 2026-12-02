import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    names = ("shipment_id", "product_id", "batch_no")

    missing = [name for name in names if name not in args or args[name] is None]
    if missing:
        raise HttpError(400, f"Missing required argument(s): {', '.join(missing)}")

    values = []
    for name in names:
        value = args[name]
        if isinstance(value, bool):
            raise HttpError(400, f"{name} must be an integer")
        try:
            if isinstance(value, int):
                parsed = value
            elif isinstance(value, str) and value.strip():
                parsed = int(value.strip())
            else:
                raise ValueError
        except (TypeError, ValueError):
            raise HttpError(400, f"{name} must be an integer")
        values.append(parsed)

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = connection.execute(
            """
            DELETE FROM shipment_lines
            WHERE shipment_id = ? AND product_id = ? AND batch_no = ?
            """,
            values,
        )
        connection.commit()
        return {"affected": cursor.rowcount}
    finally:
        connection.close()
