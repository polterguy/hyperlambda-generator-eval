from datetime import date, datetime, timezone

from runtime import HttpError


def handle(args, request, response):
    if "date" not in args or args["date"] is None:
        raise HttpError(400, "Missing mandatory argument: date")

    value = args["date"]
    if not isinstance(value, str):
        raise HttpError(400, "Argument 'date' must be an ISO 8601 date string")

    try:
        d = date.fromisoformat(value)
    except ValueError:
        raise HttpError(400, f"Invalid date: {value!r}")

    timestamp = datetime(d.year, d.month, d.day, tzinfo=timezone.utc).timestamp()
    return int(timestamp)
