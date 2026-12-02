import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "cap" not in args or args["cap"] is None:
        raise HttpError(400, "missing required argument: cap")

    try:
        cap = Decimal(str(args["cap"]))
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "invalid decimal value for argument: cap")

    if not cap.is_finite():
        raise HttpError(400, "invalid decimal value for argument: cap")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE total <= ?",
            (float(cap),),
        )
        count = cur.fetchone()[0]
    finally:
        conn.close()

    return {"count": count}
