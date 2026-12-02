from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if "minTotal" not in args:
        raise HttpError(400, "Missing required argument: minTotal")

    value = args["minTotal"]
    if isinstance(value, bool):
        raise HttpError(400, "minTotal must be a decimal")

    try:
        min_total = Decimal(str(value))
        if not min_total.is_finite():
            raise InvalidOperation
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "minTotal must be a decimal")

    import sqlite3

    conn = sqlite3.connect(db_path("generator_eval"))
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT supplier_id, SUM(total) AS sum
            FROM purchase_orders
            GROUP BY supplier_id
            HAVING SUM(total) >= ?
            ORDER BY SUM(total) DESC
            """,
            (float(min_total),),
        ).fetchall()
        return [{"supplier_id": row["supplier_id"], "sum": row["sum"]} for row in rows]
    finally:
        conn.close()
