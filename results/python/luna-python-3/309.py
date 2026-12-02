from datetime import datetime
from decimal import Decimal, InvalidOperation
import math
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    country = args.get("country")
    total = args.get("total")

    if not isinstance(name, str):
        raise HttpError(400, "name must be a string")
    if not isinstance(country, str):
        raise HttpError(400, "country must be a string")
    if isinstance(total, bool) or not isinstance(total, (int, float, str)):
        raise HttpError(400, "total must be a decimal")

    try:
        decimal_total = Decimal(str(total))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "total must be a decimal")

    if not decimal_total.is_finite():
        raise HttpError(400, "total must be a finite decimal")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            cursor = conn.execute(
                "INSERT INTO suppliers (name, country) VALUES (?, ?)",
                (name, country),
            )
            supplier_id = cursor.lastrowid

            cursor = conn.execute(
                """
                INSERT INTO purchase_orders (supplier_id, status, total, placed)
                VALUES (?, ?, ?, ?)
                """,
                (supplier_id, "draft", str(decimal_total), datetime.now().isoformat()),
            )
            order_id = cursor.lastrowid
    finally:
        conn.close()

    return {"supplier": supplier_id, "order": order_id}
