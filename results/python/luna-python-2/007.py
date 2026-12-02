from runtime import HttpError, db_path
import sqlite3


def handle(args, request, response):
    keys = ("shipment_id", "product_id", "batch_no")
    values = {}

    for name in keys:
        if name not in args or args[name] is None:
            raise HttpError(400, f"Missing required argument: {name}")
        value = args[name]
        if isinstance(value, bool) or not isinstance(value, int):
            raise HttpError(400, f"Argument {name} must be an integer")
        if not -(2**63) <= value < 2**63:
            raise HttpError(400, f"Argument {name} is out of range")
        values[name] = value

    if "qty" in args and args["qty"] is not None:
        qty = args["qty"]
        if isinstance(qty, bool) or not isinstance(qty, int):
            raise HttpError(400, "Argument qty must be an integer")
        if not -(2**63) <= qty < 2**63:
            raise HttpError(400, "Argument qty is out of range")

    columns = list(keys)
    parameters = [values[name] for name in keys]
    if "qty" in args and args["qty"] is not None:
        columns.append("qty")
        parameters.append(args["qty"])

    placeholders = ", ".join("?" for _ in columns)
    column_sql = ", ".join(columns)
    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        with connection:
            connection.execute(
                f"INSERT INTO shipment_lines ({column_sql}) VALUES ({placeholders})",
                parameters,
            )
    finally:
        connection.close()

    return values
