from datetime import datetime
from decimal import Decimal, InvalidOperation
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "supplier" not in args:
        raise HttpError(400, "Missing required argument: supplier")
    if "total" not in args:
        raise HttpError(400, "Missing required argument: total")

    supplier_value = args["supplier"]
    if isinstance(supplier_value, bool):
        raise HttpError(400, "Invalid supplier")
    try:
        supplier = int(supplier_value)
    except (TypeError, ValueError, OverflowError):
        raise HttpError(400, "Invalid supplier")
    if isinstance(supplier_value, float) and not supplier_value.is_integer():
        raise HttpError(400, "Invalid supplier")
    if isinstance(supplier_value, str) and str(supplier) != supplier_value.strip():
        raise HttpError(400, "Invalid supplier")

    total_value = args["total"]
    if isinstance(total_value, bool) or total_value is None:
        raise HttpError(400, "Invalid total")
    try:
        total = Decimal(str(total_value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Invalid total")
    if not total.is_finite():
        raise HttpError(400, "Invalid total")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        cursor = conn.execute(
            """
            INSERT INTO purchase_orders (supplier_id, status, total, placed)
            VALUES (?, ?, ?, ?)
            """,
            (supplier, "draft", str(total), datetime.now().isoformat(sep=" ")),
        )
        order_id = cursor.lastrowid

        if total < 0:
            raise HttpError(400, "Total cannot be negative")

    return {"order": order_id}
