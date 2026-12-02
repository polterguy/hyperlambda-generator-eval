from decimal import Decimal, InvalidOperation
from datetime import datetime
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "supplier" not in args:
        raise HttpError(400, "Missing required argument: supplier")
    if "total" not in args:
        raise HttpError(400, "Missing required argument: total")

    supplier_value = args["supplier"]
    if isinstance(supplier_value, bool):
        raise HttpError(400, "supplier must be an integer")
    try:
        supplier = int(supplier_value)
        if isinstance(supplier_value, float) and not supplier_value.is_integer():
            raise ValueError
        if isinstance(supplier_value, str) and str(supplier) != supplier_value.strip():
            raise ValueError
    except (TypeError, ValueError, OverflowError):
        raise HttpError(400, "supplier must be an integer")

    total_value = args["total"]
    if isinstance(total_value, bool):
        raise HttpError(400, "total must be a decimal")
    try:
        total = Decimal(str(total_value))
        if not total.is_finite():
            raise InvalidOperation
    except (InvalidOperation, TypeError, ValueError):
        raise HttpError(400, "total must be a decimal")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN")
        cursor = conn.execute(
            """
            INSERT INTO purchase_orders (supplier_id, status, total, placed)
            VALUES (?, ?, ?, ?)
            """,
            (supplier, "draft", str(total), datetime.now().isoformat(sep=" ")),
        )
        order_id = cursor.lastrowid

        if total < 0:
            conn.rollback()
            raise HttpError(400, "Total cannot be negative")

        conn.commit()
        return {"order": order_id}
    except Exception:
        if conn.in_transaction:
            conn.rollback()
        raise
    finally:
        conn.close()
