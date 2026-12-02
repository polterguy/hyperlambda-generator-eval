from decimal import Decimal, InvalidOperation
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    if "cap" not in args or args["cap"] is None or isinstance(args["cap"], bool):
        raise HttpError(400, "cap is required and must be a decimal")

    try:
        cap = Decimal(str(args["cap"]))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "cap must be a decimal")

    if not cap.is_finite():
        raise HttpError(400, "cap must be a finite decimal")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE total <= ?",
            (str(cap),),
        ).fetchone()
        return {"count": row[0]}
    finally:
        conn.close()
