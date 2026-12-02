import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if "minTotal" not in args or isinstance(args["minTotal"], bool):
        raise HttpError(400, "minTotal is required and must be a decimal")

    try:
        minimum = Decimal(str(args["minTotal"]))
        if not minimum.is_finite():
            raise InvalidOperation
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "minTotal must be a finite decimal")

    with sqlite3.connect(db_path("generator_eval")) as connection:
        rows = connection.execute(
            """
            SELECT supplier_id, SUM(total) AS total_sum
            FROM purchase_orders
            GROUP BY supplier_id
            """
        ).fetchall()

    qualifying = []
    for supplier_id, total_sum in rows:
        if total_sum is None:
            continue
        if Decimal(str(total_sum)) >= minimum:
            qualifying.append((supplier_id, total_sum))

    qualifying.sort(key=lambda item: Decimal(str(item[1])), reverse=True)
    return [{"supplier_id": supplier_id, "sum": total_sum} for supplier_id, total_sum in qualifying]
