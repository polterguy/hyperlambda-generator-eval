import re
import sqlite3
from contextlib import closing
from datetime import date

from runtime import HttpError, db_path


def handle(args, request, response):
    before = args.get("before")
    if not isinstance(before, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", before):
        raise HttpError(400, "before must be a valid date in yyyy-MM-dd format")
    try:
        date.fromisoformat(before)
    except ValueError:
        raise HttpError(400, "before must be a valid date in yyyy-MM-dd format") from None

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        with conn:
            cursor = conn.execute(
                "UPDATE purchase_orders SET status = ? WHERE status = ? AND placed < ?",
                ("sent", "draft", before),
            )
            changed = cursor.rowcount
    return changed
