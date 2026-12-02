import sqlite3
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "invalid arguments")

    if "supplier" not in args:
        raise HttpError(400, "missing mandatory argument 'supplier'")
    supplier = args["supplier"]
    if isinstance(supplier, bool) or not isinstance(supplier, int):
        raise HttpError(400, "argument 'supplier' must be an integer")

    if "total" not in args:
        raise HttpError(400, "missing mandatory argument 'total'")
    raw_total = args["total"]
    if isinstance(raw_total, bool) or not isinstance(raw_total, (int, float, str)):
        raise HttpError(400, "argument 'total' must be a decimal number")
    try:
        total = Decimal(str(raw_total))
    except InvalidOperation:
        raise HttpError(400, "argument 'total' must be a decimal number")
    if not total.is_finite():
        raise HttpError(400, "argument 'total' must be a finite decimal number")

    placed = datetime.now(timezone.utc).isoformat()

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute(
            "INSERT INTO purchase_orders (supplier_id, status, total, placed) "
            "VALUES (?, 'received', ?, ?)",
            (supplier, float(total), placed),
        )
        row = conn.execute(
            "SELECT SUM(total) FROM purchase_orders WHERE supplier_id = ?",
            (supplier,),
        ).fetchone()
        total_sum = row[0] if row is not None else None
    finally:
        conn.rollback()
        conn.close()

    if total_sum is None:
        total_sum = 0

    log("info", "computed rolled-back purchase order sum", supplier=supplier, sum=total_sum)
    return {"sum": total_sum}
