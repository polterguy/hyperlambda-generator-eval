import sqlite3
from contextlib import closing
from datetime import date

from runtime import HttpError, db_path


def read_date(args, name):
    value = args.get(name)
    if not isinstance(value, str):
        raise HttpError(400, f"'{name}' must be an ISO 8601 date.")
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise HttpError(400, f"'{name}' must be an ISO 8601 date.") from None


def handle(args, request, response):
    start = read_date(args, "from")
    end = read_date(args, "until")

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        (count,) = connection.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE placed > ? AND placed < ?",
            (start, end),
        ).fetchone()

    return {"count": count}
