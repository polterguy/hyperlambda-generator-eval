from datetime import date
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    before = args.get("before")
    if not isinstance(before, str):
        raise HttpError(400, "before must be a date in yyyy-MM-dd format")

    try:
        parsed = date.fromisoformat(before)
    except ValueError:
        raise HttpError(400, "before must be a date in yyyy-MM-dd format")

    if parsed.isoformat() != before:
        raise HttpError(400, "before must be a date in yyyy-MM-dd format")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        conn.execute("BEGIN")
        cursor = conn.execute(
            """
            UPDATE purchase_orders
            SET status = 'sent'
            WHERE status = 'draft' AND placed < ?
            """,
            (before,),
        )
        changed = cursor.rowcount
        conn.commit()
        return changed
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
