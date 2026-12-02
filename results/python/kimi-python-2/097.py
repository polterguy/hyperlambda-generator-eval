import sqlite3
from decimal import Decimal, InvalidOperation

from runtime import HttpError, db_path, log


def handle(args, request, response):
    if "cap" not in args or args["cap"] is None:
        raise HttpError(400, "missing required argument: cap")

    raw = args["cap"]
    if isinstance(raw, bool):
        raise HttpError(400, "cap must be a decimal number")

    try:
        cap = Decimal(str(raw).strip())
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "cap must be a valid decimal number")

    if not cap.is_finite():
        raise HttpError(400, "cap must be a finite decimal number")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "SELECT COUNT(*) FROM purchase_orders "
            "WHERE CAST(total AS REAL) <= CAST(? AS REAL)",
            (str(cap),),
        )
        count = cur.fetchone()[0]
    except sqlite3.Error as exc:
        log("error", "database query failed", error=str(exc))
        raise HttpError(500, "database query failed")
    finally:
        conn.close()

    log("info", "counted purchase orders", cap=str(cap), count=count)
    return {"count": count}
