from datetime import datetime
import sqlite3

from runtime import HttpError, db_path


def handle(args, request, response):
    dates = {}
    for name in ("from", "until"):
        value = args.get(name)
        if not isinstance(value, str):
            raise HttpError(400, f"'{name}' must be an ISO 8601 date")
        try:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise HttpError(400, f"'{name}' must be an ISO 8601 date")
        dates[name] = value

    connection = sqlite3.connect(db_path("generator_eval"))
    try:
        row = connection.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE placed > ? AND placed < ?",
            (dates["from"], dates["until"]),
        ).fetchone()
        return {"count": row[0]}
    finally:
        connection.close()
