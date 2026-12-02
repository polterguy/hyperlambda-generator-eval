from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if "minTotal" not in args or isinstance(args["minTotal"], bool):
        raise HttpError(400, "minTotal is required and must be a decimal")

    try:
        min_total = Decimal(str(args["minTotal"]))
        if not min_total.is_finite():
            raise ValueError
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "minTotal must be a finite decimal")

    with __import__("sqlite3").connect(db_path("generator_eval")) as conn:
        rows = conn.execute(
            """
            SELECT supplier_id, SUM(total) AS total_sum
            FROM purchase_orders
            GROUP BY supplier_id
            """
        ).fetchall()

    results = []
    for supplier_id, total_sum in rows:
        if total_sum is not None and Decimal(str(total_sum)) >= min_total:
            results.append({"supplier_id": supplier_id, "sum": total_sum})

    results.sort(key=lambda row: Decimal(str(row["sum"])), reverse=True)
    return results
