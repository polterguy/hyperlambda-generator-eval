import sqlite3
from datetime import datetime
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path, log


def handle(args, request, response):
    if "supplier" not in args:
        raise HttpError(400, "missing mandatory argument: supplier")
    if "total" not in args:
        raise HttpError(400, "missing mandatory argument: total")

    supplier = args["supplier"]
    if isinstance(supplier, bool):
        raise HttpError(400, "supplier must be an integer")
    try:
        if isinstance(supplier, int):
            supplier_id = supplier
        elif isinstance(supplier, str):
            supplier_id = int(supplier.strip())
        else:
            raise ValueError("not an int")
    except (TypeError, ValueError):
        raise HttpError(400, "supplier must be an integer")

    raw_total = args["total"]
    if isinstance(raw_total, bool):
        raise HttpError(400, "total must be a decimal number")
    try:
        total = Decimal(str(raw_total))
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "total must be a decimal number")

    placed = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute(
            "INSERT INTO purchase_orders (supplier_id, status, total, placed) "
            "VALUES (?, ?, ?, ?)",
            (supplier_id, "received", float(total), placed),
        )
        row = conn.execute(
            "SELECT SUM(total) FROM purchase_orders WHERE supplier_id = ?",
            (supplier_id,),
        ).fetchone()
        total_sum = row[0] if row and row[0] is not None else 0
    finally:
        conn.rollback()
        conn.close()

    log("info", "purchase order rolled back", supplier_id=supplier_id, sum=total_sum)
    return {"sum": total_sum}
