from datetime import datetime
from decimal import Decimal, InvalidOperation
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier = args.get("supplier")
    if isinstance(supplier, bool) or not isinstance(supplier, int):
        raise HttpError(400, "Invalid supplier")

    raw_total = args.get("total")
    if raw_total is None or isinstance(raw_total, bool):
        raise HttpError(400, "Invalid total")
    try:
        total = Decimal(str(raw_total))
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "Invalid total")
    if not total.is_finite():
        raise HttpError(400, "Invalid total")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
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
    finally:
        conn.close()
