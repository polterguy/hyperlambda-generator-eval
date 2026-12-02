import re
import sqlite3
from datetime import date

from runtime import HttpError, db_path

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def handle(args, request, response):
    before = args.get("before")
    if before is None:
        raise HttpError(400, "Missing mandatory argument: before")
    if not isinstance(before, str) or not _DATE_RE.match(before):
        raise HttpError(400, "Argument 'before' must be a date string in yyyy-MM-dd format")
    try:
        date.fromisoformat(before)
    except ValueError:
        raise HttpError(400, "Argument 'before' is not a valid calendar date")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cur = conn.execute(
            "UPDATE purchase_orders SET status = 'sent' "
            "WHERE status = 'draft' AND placed < ?",
            (before,),
        )
        conn.commit()
        changed = cur.rowcount
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    return changed
