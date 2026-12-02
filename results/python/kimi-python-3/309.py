import sqlite3
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str) or not name:
        raise HttpError(400, "Missing or invalid mandatory argument: name")

    country = args.get("country")
    if not isinstance(country, str) or not country:
        raise HttpError(400, "Missing or invalid mandatory argument: country")

    if "total" not in args:
        raise HttpError(400, "Missing mandatory argument: total")
    try:
        total = Decimal(str(args["total"]))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Invalid decimal argument: total")
    if not total.is_finite():
        raise HttpError(400, "Invalid decimal argument: total")

    placed = datetime.now(timezone.utc).isoformat()

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO suppliers (name, country) VALUES (?, ?)",
                (name, country),
            )
            supplier_id = cur.lastrowid
            cur = conn.execute(
                "INSERT INTO purchase_orders (supplier_id, status, total, placed) "
                "VALUES (?, ?, ?, ?)",
                (supplier_id, "draft", float(total), placed),
            )
            order_id = cur.lastrowid
    finally:
        conn.close()

    return {"supplier": supplier_id, "order": order_id}
