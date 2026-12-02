import sqlite3
from contextlib import closing
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    raw_cap = args.get("cap")
    if isinstance(raw_cap, bool) or not isinstance(raw_cap, (str, int, float, Decimal)):
        raise HttpError(400, "cap must be a finite decimal")

    try:
        cap = Decimal(str(raw_cap))
    except InvalidOperation:
        raise HttpError(400, "cap must be a finite decimal") from None

    if not cap.is_finite():
        raise HttpError(400, "cap must be a finite decimal")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        (count,) = conn.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE total <= CAST(? AS NUMERIC)",
            (str(cap),),
        ).fetchone()

    return {"count": count}
