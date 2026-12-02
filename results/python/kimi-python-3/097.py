import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path


def handle(args, request, response):
    if not isinstance(args, dict) or "cap" not in args:
        raise HttpError(400, "Missing required argument: cap")

    raw = args["cap"]
    if isinstance(raw, bool) or not isinstance(raw, (int, float, str)):
        raise HttpError(400, "Argument 'cap' must be a decimal number")

    try:
        cap = Decimal(str(raw))
    except InvalidOperation:
        raise HttpError(400, "Argument 'cap' must be a valid decimal number")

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
