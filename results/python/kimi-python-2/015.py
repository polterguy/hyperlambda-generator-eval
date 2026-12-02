import sqlite3
from datetime import datetime

from runtime import HttpError, db_path


def handle(args, request, response):
    if request.method != "post":
        raise HttpError(405, "Method not allowed")

    date_from = args.get("from")
    date_until = args.get("until")

    if date_from is None or date_until is None:
        raise HttpError(400, "Missing required arguments: 'from' and 'until'")
    if not isinstance(date_from, str) or not isinstance(date_until, str):
        raise HttpError(400, "Arguments 'from' and 'until' must be ISO 8601 date strings")

    try:
        datetime.fromisoformat(date_from)
        datetime.fromisoformat(date_until)
    except ValueError:
        raise HttpError(400, "Arguments 'from' and 'until' must be valid ISO 8601 dates")

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE placed > ? AND placed < ?",
            (date_from, date_until),
        ).fetchone()
    finally:
        conn.close()

    return {"count": row[0]}
