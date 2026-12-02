import sqlite3
from datetime import datetime

from runtime import HttpError, db_path


def _parse_date(name, value):
    if value is None:
        raise HttpError(400, f"missing required argument: {name}")
    if not isinstance(value, str):
        raise HttpError(400, f"argument '{name}' must be an ISO 8601 date string")
    try:
        datetime.fromisoformat(value)
    except ValueError:
        raise HttpError(400, f"argument '{name}' is not a valid ISO 8601 date")
    return value


def handle(args, request, response):
    date_from = _parse_date("from", args.get("from"))
    date_until = _parse_date("until", args.get("until"))

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        cursor = conn.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE placed > ? AND placed < ?",
            (date_from, date_until),
        )
        count = cursor.fetchone()[0]
    finally:
        conn.close()

    return {"count": count}
