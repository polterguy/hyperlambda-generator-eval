from datetime import datetime
from decimal import Decimal, InvalidOperation
import math
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier = args.get("supplier")
    if isinstance(supplier, bool) or not isinstance(supplier, int):
        raise HttpError(400, "supplier must be an integer")

    total_value = args.get("total")
    if isinstance(total_value, bool) or not isinstance(total_value, (int, float)):
        raise HttpError(400, "total must be a decimal number")
    if isinstance(total_value, float) and not math.isfinite(total_value):
        raise HttpError(400, "total must be a finite decimal number")
    try:
        total = Decimal(str(total_value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "total must be a decimal number")
    if not total.is_finite():
        raise HttpError(400, "total must be a finite decimal number")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN")
        conn.execute(
            """
            INSERT INTO purchase_orders (supplier_id, status, total, placed)
            VALUES (?, ?, ?, ?)
            """,
            (supplier, "received", str(total), datetime.now().isoformat(sep=" ")),
        )
        row = conn.execute(
            "SELECT SUM(total) FROM purchase_orders WHERE supplier_id = ?",
            (supplier,),
        ).fetchone()
        result = {"sum": row[0]}
        conn.rollback()
        return result
    finally:
        conn.close()
