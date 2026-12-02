import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if "minTotal" not in args:
        raise HttpError(400, "missing required argument 'minTotal'")

    raw = args["minTotal"]
    if isinstance(raw, bool):
        raise HttpError(400, "'minTotal' must be a decimal number")
    try:
        min_total = Decimal(str(raw))
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "'minTotal' must be a decimal number")
    if not min_total.is_finite():
        raise HttpError(400, "'minTotal' must be a finite decimal number")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        rows = conn.execute(
            """
            SELECT supplier_id, SUM(total) AS sum
            FROM purchase_orders
            GROUP BY supplier_id
            HAVING SUM(total) >= ?
            ORDER BY sum DESC
            """,
            (float(min_total),),
        ).fetchall()
    finally:
        conn.close()

    return [{"supplier_id": supplier_id, "sum": total} for supplier_id, total in rows]
