import sqlite3
from contextlib import closing
from datetime import datetime

from runtime import HttpError, db_path


def handle(args, request, response):
    bounds = []
    for name in ("from", "until"):
        value = args.get(name)
        if not isinstance(value, str):
            raise HttpError(400, f"'{name}' must be an ISO 8601 date.")
        try:
            datetime.fromisoformat(value)
        except ValueError:
            raise HttpError(400, f"'{name}' must be an ISO 8601 date.") from None
        bounds.append(value)

    with closing(sqlite3.connect(db_path("generator_eval"))) as connection:
        count, = connection.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE placed > ? AND placed < ?",
            bounds,
        ).fetchone()

    return {"count": count}
