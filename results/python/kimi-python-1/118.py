from datetime import date, datetime

from runtime import HttpError


def _parse_date(value, name):
    """Parse an ISO 8601 date (or datetime) string into a date."""
    if not isinstance(value, str) or not value.strip():
        raise HttpError(400, f"Argument '{name}' must be an ISO 8601 date string")
    text = value.strip()
    try:
        return date.fromisoformat(text)
    except ValueError:
        pass
    try:
        return datetime.fromisoformat(text).date()
    except ValueError:
        raise HttpError(400, f"Argument '{name}' is not a valid ISO 8601 date: {value!r}")


def handle(args, request, response):
    if "start" not in args:
        raise HttpError(400, "Missing mandatory argument 'start'")
    if "end" not in args:
        raise HttpError(400, "Missing mandatory argument 'end'")

    start = _parse_date(args["start"], "start")
    end = _parse_date(args["end"], "end")

    return (end - start).days
