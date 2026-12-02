import re
import sqlite3
from contextlib import closing
from datetime import date

from runtime import HttpError, db_path


def handle(args, request, response):
    before = args.get("before")
    if not isinstance(before, str) or re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", before) is None:
        raise HttpError(400, "before is required and must be a date in yyyy-MM-dd format.")

    try:
        date.fromisoformat(before)
    except ValueError:
        raise HttpError(400, "before must be a valid calendar date.") from None

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        with connection:
            cursor = connection.execute(
                """
                UPDATE purchase_orders
                SET status = 'sent'
                WHERE status = 'draft' AND placed < ?
                """,
                (before,),
            )
            changed = cursor.rowcount

    return changed
