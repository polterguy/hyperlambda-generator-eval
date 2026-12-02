import sqlite3
from contextlib import closing
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    name = args.get("name")
    country = args.get("country")
    for field, value in (("name", name), ("country", country)):
        if not isinstance(value, str):
            raise HttpError(400, f"{field} is required and must be a string")

    raw_total = args.get("total")
    if isinstance(raw_total, bool) or not isinstance(raw_total, (str, int, float)):
        raise HttpError(400, "total is required and must be a decimal")
    try:
        total = Decimal(str(raw_total))
    except InvalidOperation:
        raise HttpError(400, "total must be a decimal") from None
    if not total.is_finite():
        raise HttpError(400, "total must be a finite decimal")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            supplier_id = conn.execute(
                "INSERT INTO suppliers (name, country) VALUES (?, ?)",
                (name, country),
            ).lastrowid
            order_id = conn.execute(
                """
                INSERT INTO purchase_orders (supplier_id, status, total, placed)
                VALUES (?, 'draft', ?, CURRENT_TIMESTAMP)
                """,
                (supplier_id, str(total)),
            ).lastrowid

    return {"supplier": supplier_id, "order": order_id}
