from runtime import HttpError, path, virtual, db_path, log
from datetime import date, datetime, timezone


def handle(args, request, response):
    if not isinstance(args, dict) or "date" not in args or args["date"] is None:
        raise HttpError(400, "Missing mandatory argument: date")

    raw = args["date"]
    if isinstance(raw, datetime):
        dt = raw
    elif isinstance(raw, date):
        dt = datetime(raw.year, raw.month, raw.day)
    elif isinstance(raw, str):
        text = raw.strip()
        parsed = None
        try:
            parsed = date.fromisoformat(text)
        except ValueError:
            try:
                parsed = datetime.fromisoformat(text)
            except ValueError:
                raise HttpError(400, "Invalid argument: date must be an ISO 8601 date string")
        if isinstance(parsed, datetime):
            dt = parsed
        else:
            dt = datetime(parsed.year, parsed.month, parsed.day)
    else:
        raise HttpError(400, "Invalid argument: date must be an ISO 8601 date string")

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    return int(dt.timestamp())
