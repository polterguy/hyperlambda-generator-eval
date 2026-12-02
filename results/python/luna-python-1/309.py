from decimal import Decimal, InvalidOperation
from datetime import datetime
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    country = args.get("country")
    raw_total = args.get("total")

    if not isinstance(name, str):
        raise HttpError(400, "name must be a string")
    if not isinstance(country, str):
        raise HttpError(400, "country must be a string")
    if raw_total is None or isinstance(raw_total, bool):
        raise HttpError(400, "total must be a decimal")

    try:
        total = Decimal(str(raw_total))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "total must be a decimal")
    if not total.is_finite():
        raise HttpError(400, "total must be a finite decimal")

    with sqlite3.connect(db_path("generator_eval")) as conn:
        conn.execute("BEGIN")
        supplier_cursor = conn.execute(
            "INSERT INTO suppliers (name, country) VALUES (?, ?)",
            (name, country),
        )
        supplier_id = supplier_cursor.lastrowid

        order_cursor = conn.execute(
            """INSERT INTO purchase_orders (supplier_id, status, total, placed)
               VALUES (?, ?, ?, ?)""",
            (supplier_id, "draft", str(total), datetime.now().isoformat()),
        )
        order_id = order_cursor.lastrowid

    return {"supplier": supplier_id, "order": order_id}
