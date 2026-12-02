import sqlite3
from contextlib import closing
from datetime import date

from runtime import HttpError, db_path


def _parse_date(args, name):
    value = args.get(name)
    if isinstance(value, str):
        try:
            return date.fromisoformat(value).isoformat()
        except ValueError:
            pass
    raise HttpError(400, f"'{name}' is required and must be an ISO 8601 date.")


def handle(args, request, response):
    start = _parse_date(args, "from")
    end = _parse_date(args, "until")

    with closing(sqlite3.connect(db_path("generator_eval"))) as conn:
        (count,) = conn.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE placed > ? AND placed < ?",
            (start, end),
        ).fetchone()

    return {"count": count}
