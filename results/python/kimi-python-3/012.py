import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if "minTotal" not in args:
        raise HttpError(400, "Missing required argument: minTotal")

    raw_min_total = args["minTotal"]
    if isinstance(raw_min_total, bool):
        raise HttpError(400, "Argument 'minTotal' must be a decimal number")

    try:
        min_total = Decimal(str(raw_min_total))
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "Argument 'minTotal' must be a valid decimal number")

    if not min_total.is_finite():
        raise HttpError(400, "Argument 'minTotal' must be a finite decimal number")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            'SELECT supplier_id, SUM(total) AS "sum" '
            "FROM purchase_orders "
            "GROUP BY supplier_id "
            'HAVING "sum" >= ? '
            'ORDER BY "sum" DESC',
            (float(min_total),),
        )
        return [
            {"supplier_id": supplier_id, "sum": total_sum}
            for supplier_id, total_sum in cursor.fetchall()
        ]
    finally:
        conn.close()
