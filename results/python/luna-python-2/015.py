from datetime import datetime

from runtime import HttpError, db_path


def handle(args, request, response):
    dates = {}
    for name in ("from", "until"):
        value = args.get(name)
        if not isinstance(value, str):
            raise HttpError(400, f"'{name}' must be an ISO 8601 date string")
        try:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            raise HttpError(400, f"'{name}' must be an ISO 8601 date string")
        dates[name] = value

    connection = None
    try:
        connection = __import__("sqlite3").connect(db_path("generator_eval"))
        row = connection.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE placed > ? AND placed < ?",
            (dates["from"], dates["until"]),
        ).fetchone()
        return {"count": row[0]}
    finally:
        if connection is not None:
            connection.close()
