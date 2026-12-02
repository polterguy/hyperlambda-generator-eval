import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def _as_long(name, value):
    """Validate and normalize a mandatory 'long' argument."""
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
            pass
    raise HttpError(400, "Argument '%s' must be a long integer" % name)


def _as_decimal(name, value):
    """Validate and normalize an optional 'decimal' argument."""
    if isinstance(value, bool):
        raise HttpError(400, "Argument '%s' must be a decimal number" % name)
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return float(Decimal(value.strip()))
        except (InvalidOperation, ValueError):
            pass
    raise HttpError(400, "Argument '%s' must be a decimal number" % name)


def handle(args, request, response):
    # Mandatory argument: product_id (long)
    if "product_id" not in args or args["product_id"] is None:
        raise HttpError(400, "Missing mandatory argument 'product_id'")
    product_id = _as_long("product_id", args["product_id"])

    # Build the SET clause with only the columns actually supplied.
    assignments = []
    params = []

    if "title" in args:
        title = args["title"]
        if not isinstance(title, str):
            raise HttpError(400, "Argument 'title' must be a string")
        assignments.append("title = ?")
        params.append(title)

    if "price" in args:
        assignments.append("price = ?")
        params.append(_as_decimal("price", args["price"]))

    affected = 0
    if assignments:
        params.append(product_id)
        sql = "UPDATE products SET %s WHERE product_id = ?" % ", ".join(assignments)
        conn = sqlite3.connect(db_path("generator_eval"))
        try:
            cursor = conn.execute(sql, params)
            conn.commit()
            affected = cursor.rowcount
        finally:
            conn.close()

    return {"affected": affected}
