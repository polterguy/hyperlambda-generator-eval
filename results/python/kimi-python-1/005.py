import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, path, virtual, db_path, log


def _parse_long(value, name):
    if isinstance(value, bool):
        raise HttpError(400, "'{}' must be an integer".format(name))
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value.strip(), 10)
        except ValueError:
            raise HttpError(400, "'{}' must be an integer".format(name))
    raise HttpError(400, "'{}' must be an integer".format(name))


def _parse_decimal(value, name):
    if isinstance(value, bool):
        raise HttpError(400, "'{}' must be a decimal".format(name))
    try:
        parsed = Decimal(str(value))
    except InvalidOperation:
        raise HttpError(400, "'{}' must be a decimal".format(name))
    return float(parsed)


def handle(args, request, response):
    if "product_id" not in args or args["product_id"] is None:
        raise HttpError(400, "'product_id' is required")
    product_id = _parse_long(args["product_id"], "product_id")

    assignments = []
    params = []

    if "title" in args and args["title"] is not None:
        title = args["title"]
        if not isinstance(title, str):
            title = str(title)
        assignments.append("title = ?")
        params.append(title)

    if "price" in args and args["price"] is not None:
        assignments.append("price = ?")
        params.append(_parse_decimal(args["price"], "price"))

    if not assignments:
        return {"affected": 0}

    sql = "UPDATE products SET {} WHERE product_id = ?".format(", ".join(assignments))
    params.append(product_id)

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(sql, params)
        conn.commit()
        affected = cursor.rowcount
    finally:
        conn.close()

    log("info", "product updated", product_id=product_id, affected=affected)
    return {"affected": affected}
