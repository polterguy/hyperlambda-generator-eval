import re
import sqlite3
from datetime import datetime

from runtime import HttpError, db_path


def handle(args, request, response):
    before = args.get("before")

    if before is None:
        raise HttpError(400, "Missing mandatory argument: before")
    if not isinstance(before, str):
        raise HttpError(400, "Argument 'before' must be a string")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", before):
        raise HttpError(400, "Argument 'before' must be a date in yyyy-MM-dd format")
    try:
        datetime.strptime(before, "%Y-%m-%d")
    except ValueError:
        raise HttpError(400, "Argument 'before' is not a valid date")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        with conn:
            cursor = conn.execute(
                "UPDATE purchase_orders SET status = 'sent' "
                "WHERE status = 'draft' AND placed < ?",
                (before,),
            )
            changed = cursor.rowcount
    finally:
        conn.close()

    return changed
