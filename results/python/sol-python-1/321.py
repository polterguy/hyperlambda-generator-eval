import math
import sqlite3
from contextlib import closing
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier = args.get("supplier")
    if type(supplier) is not int or not -(2**63) <= supplier < 2**63:
        raise HttpError(400, "supplier must be a valid integer")

    raw_total = args.get("total")
    if type(raw_total) not in (int, float, str):
        raise HttpError(400, "total must be a valid decimal")
    try:
        total = Decimal(str(raw_total))
        if not total.is_finite() or not math.isfinite(float(total)):
            raise ValueError
    except (InvalidOperation, ValueError, OverflowError):
        raise HttpError(400, "total must be a finite decimal within SQLite's numeric range")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        conn.execute("BEGIN")
        try:
            conn.execute(
                """
                INSERT INTO purchase_orders (supplier_id, status, total, placed)
                VALUES (?, 'received', ?, CURRENT_TIMESTAMP)
                """,
                (supplier, str(total)),
            )
            (supplier_sum,) = conn.execute(
                "SELECT SUM(total) FROM purchase_orders WHERE supplier_id = ?",
                (supplier,),
            ).fetchone()
        finally:
            conn.rollback()

    return {"sum": supplier_sum}
