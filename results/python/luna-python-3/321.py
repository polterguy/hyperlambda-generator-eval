import sqlite3
from datetime import datetime
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier = args.get("supplier")
    if isinstance(supplier, bool) or not isinstance(supplier, int):
        raise HttpError(400, "supplier must be an integer")

    raw_total = args.get("total")
    if raw_total is None or isinstance(raw_total, bool):
        raise HttpError(400, "total must be a decimal")
    try:
        total = Decimal(str(raw_total))
        if not total.is_finite():
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        raise HttpError(400, "total must be a decimal")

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
        result = conn.execute(
            "SELECT SUM(total) FROM purchase_orders WHERE supplier_id = ?",
            (supplier,),
        ).fetchone()[0]
        conn.rollback()
        return {"sum": result if result is not None else 0}
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
