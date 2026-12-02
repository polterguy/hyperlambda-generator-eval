import sqlite3
from datetime import datetime
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Invalid arguments")

    if "supplier" not in args:
        raise HttpError(400, "Missing mandatory argument: supplier")
    supplier = args["supplier"]
    if isinstance(supplier, bool) or not isinstance(supplier, int):
        raise HttpError(400, "Invalid argument: supplier must be an integer")

    if "total" not in args:
        raise HttpError(400, "Missing mandatory argument: total")
    raw_total = args["total"]
    if isinstance(raw_total, bool) or not isinstance(raw_total, (int, float, str)):
        raise HttpError(400, "Invalid argument: total must be a decimal")
    try:
        total = Decimal(str(raw_total))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Invalid argument: total must be a decimal")
    if not total.is_finite():
        raise HttpError(400, "Invalid argument: total must be a decimal")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:  # commits on success, rolls back on any exception
            cursor = conn.execute(
                "INSERT INTO purchase_orders (supplier_id, status, total, placed) "
                "VALUES (?, ?, ?, ?)",
                (supplier, "draft", float(total), datetime.now().isoformat()),
            )
            if total < 0:
                raise HttpError(400, "Total cannot be negative")
        return {"order": cursor.lastrowid}
    finally:
        conn.close()
