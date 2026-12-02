import sqlite3
from datetime import datetime

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier = args.get("supplier")
    if supplier is None or isinstance(supplier, bool) or not isinstance(supplier, int):
        raise HttpError(400, "Missing or invalid argument: supplier")

    total = args.get("total")
    if total is None or isinstance(total, bool) or not isinstance(total, (int, float)):
        raise HttpError(400, "Missing or invalid argument: total")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            cursor = conn.execute(
                "INSERT INTO purchase_orders (supplier_id, status, total, placed) "
                "VALUES (?, ?, ?, ?)",
                (supplier, "draft", total, datetime.now().isoformat()),
            )
            order_id = cursor.lastrowid
            if total < 0:
                raise HttpError(400, "Total cannot be negative")
    finally:
        conn.close()

    return {"order": order_id}
