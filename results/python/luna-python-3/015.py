from datetime import date, datetime

from runtime import HttpError, db_path


def _validate_iso_date(value, name):
    if not isinstance(value, str) or not value:
        raise HttpError(400, f"'{name}' must be an ISO 8601 date string")
    try:
        try:
            datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            date.fromisoformat(value)
    except ValueError:
        raise HttpError(400, f"'{name}' must be an ISO 8601 date string")


def handle(args, request, response):
    if "from" not in args:
        raise HttpError(400, "Missing required argument 'from'")
    if "until" not in args:
        raise HttpError(400, "Missing required argument 'until'")

    from_date = args["from"]
    until_date = args["until"]
    _validate_iso_date(from_date, "from")
    _validate_iso_date(until_date, "until")

    import sqlite3

    with sqlite3.connect(db_path("generator_eval")) as conn:
        row = conn.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE placed > ? AND placed < ?",
            (from_date, until_date),
        ).fetchone()

    return {"count": row[0]}
