import sqlite3

from dateutil import parser as date_parser
from runtime import HttpError, db_path


def _parse_date(name, value):
    if not isinstance(value, str):
        raise HttpError(400, f'Argument "{name}" must be an ISO 8601 date string')
    try:
        date_parser.isoparse(value)
    except (ValueError, OverflowError):
        raise HttpError(400, f'Argument "{name}" is not a valid ISO 8601 date: {value!r}')
    return value


def handle(args, request, response):
    from_str = args.get("from")
    until_str = args.get("until")
    if from_str is None:
        raise HttpError(400, 'Missing required argument: "from"')
    if until_str is None:
        raise HttpError(400, 'Missing required argument: "until"')

    from_date = _parse_date("from", from_str)
    until_date = _parse_date("until", until_str)

    conn = sqlite3.connect(db_path("generator_eval"))
    try:
        row = conn.execute(
            "SELECT COUNT(*) FROM purchase_orders WHERE placed > ? AND placed < ?",
            (from_date, until_date),
        ).fetchone()
    finally:
        conn.close()

    return {"count": row[0]}
