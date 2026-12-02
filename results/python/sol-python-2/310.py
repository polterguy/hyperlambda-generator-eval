import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier = args.get("supplier")
    if type(supplier) is not int or not -(2**63) <= supplier < 2**63:
        raise HttpError(400, "supplier must be an integer")

    raw_total = args.get("total")
    if type(raw_total) not in (str, int, float):
        raise HttpError(400, "total must be a decimal")
    try:
        total = Decimal(str(raw_total))
    except InvalidOperation:
        raise HttpError(400, "total must be a decimal") from None
    if not total.is_finite():
        raise HttpError(400, "total must be a finite decimal")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            connection.execute("BEGIN")
            cursor = connection.execute(
                """
                INSERT INTO purchase_orders (supplier_id, status, total, placed)
                VALUES (?, ?, ?, ?)
                """,
                (supplier, "draft", str(total), datetime.now(timezone.utc).isoformat()),
            )
            if total < 0:
                raise HttpError(400, "Total cannot be negative")
            order_id = cursor.lastrowid

    return {"order": order_id}
