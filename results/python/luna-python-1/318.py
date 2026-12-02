import re
import sqlite3
from datetime import datetime

from runtime import HttpError, db_path


def handle(args, request, response):
    before = args.get("before")
    if not isinstance(before, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", before):
        raise HttpError(400, "before must be a date in yyyy-MM-dd format")
    try:
        datetime.strptime(before, "%Y-%m-%d")
    except ValueError:
        raise HttpError(400, "before must be a valid date in yyyy-MM-dd format")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN")
        cursor = conn.execute(
            "UPDATE purchase_orders SET status = ? WHERE status = ? AND placed < ?",
            ("sent", "draft", before),
        )
        changed = cursor.rowcount
        conn.commit()
        return changed
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
