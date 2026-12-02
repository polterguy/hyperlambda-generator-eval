import math
import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    supplier = args.get("supplier")
    if type(supplier) is not int or not -(2**63) <= supplier < 2**63:
        raise HttpError(400, "supplier must be a 64-bit integer")

    raw_total = args.get("total")
    if type(raw_total) not in (int, float, str):
        raise HttpError(400, "total must be a finite decimal")
    try:
        total = Decimal(str(raw_total))
        if not total.is_finite() or not math.isfinite(float(total)):
            raise ValueError
    except (InvalidOperation, OverflowError, ValueError):
        raise HttpError(400, "total must be a finite decimal") from None

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        connection.execute("BEGIN")
        connection.execute(
            """
            INSERT INTO purchase_orders (supplier_id, status, total, placed)
            VALUES (?, 'received', ?, CURRENT_TIMESTAMP)
            """,
            (supplier, str(total)),
        )
        result = connection.execute(
            "SELECT SUM(total) FROM purchase_orders WHERE supplier_id = ?",
            (supplier,),
        ).fetchone()[0]
    finally:
        try:
            connection.rollback()
        finally:
            connection.close()

    return {"sum": result}
