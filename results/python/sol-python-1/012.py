import sqlite3
from contextlib import closing
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if "minTotal" not in args:
        raise HttpError(400, "minTotal is required")

    value = args["minTotal"]
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise HttpError(400, "minTotal must be a finite decimal")

    try:
        minimum = Decimal(str(value))
    except InvalidOperation:
        raise HttpError(400, "minTotal must be a finite decimal") from None

    if not minimum.is_finite():
        raise HttpError(400, "minTotal must be a finite decimal")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        rows = connection.execute(
            """
            SELECT supplier_id, SUM(total) AS "sum"
            FROM purchase_orders
            GROUP BY supplier_id
            HAVING SUM(total) >= CAST(? AS NUMERIC)
            ORDER BY "sum" DESC
            """,
            (str(minimum),),
        )
        return [{"supplier_id": supplier_id, "sum": total} for supplier_id, total in rows]
