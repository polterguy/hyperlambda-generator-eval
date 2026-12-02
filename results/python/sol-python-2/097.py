import math
import sqlite3
from contextlib import closing
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    cap = args.get("cap")
    if isinstance(cap, bool) or not isinstance(cap, (str, int, float)):
        raise HttpError(400, "cap must be a finite decimal")

    try:
        decimal_cap = Decimal(str(cap))
    except InvalidOperation:
        raise HttpError(400, "cap must be a finite decimal") from None
    if not decimal_cap.is_finite():
        raise HttpError(400, "cap must be a finite decimal")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE total <= CAST(? AS NUMERIC)",
            (str(decimal_cap),),
        ).fetchone()[0]

    return {"count": count}
