from datetime import datetime
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    for field in ("name", "country", "total"):
        if field not in args:
            raise HttpError(400, f"Missing required argument: {field}")

    name = args["name"]
    country = args["country"]
    if not isinstance(name, str):
        raise HttpError(400, "name must be a string")
    if not isinstance(country, str):
        raise HttpError(400, "country must be a string")

    raw_total = args["total"]
    if isinstance(raw_total, bool) or not isinstance(raw_total, (int, float, str)):
        raise HttpError(400, "total must be a decimal")
    try:
        total = Decimal(str(raw_total))
    except InvalidOperation:
        raise HttpError(400, "total must be a decimal")
    if not total.is_finite():
        raise HttpError(400, "total must be a finite decimal")

    import sqlite3

    with sqlite3.connect(db_path("generator_eval")) as conn:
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
            (supplier_id, "draft", str(total), datetime.now().isoformat()),
        )
        order_id = cursor.lastrowid

    return {"supplier": supplier_id, "order": order_id}
