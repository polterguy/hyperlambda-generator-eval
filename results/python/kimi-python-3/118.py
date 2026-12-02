from datetime import datetime, timezone

from runtime import HttpError


def _parse_date(value, name):
    """Parse an ISO 8601 date/datetime string, normalizing to a naive datetime."""
    if not isinstance(value, str) or not value.strip():
        raise HttpError(
            400, f"Argument '{name}' must be an ISO 8601 date string"
        )
    text = value.strip()
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        try:
            from dateutil import parser

            dt = parser.isoparse(text)
        except (ValueError, OverflowError):
            raise HttpError(
                400,
                f"Argument '{name}' is not a valid ISO 8601 date: {value!r}",
            )
    # Normalize timezone-aware values so any pair can be subtracted.
    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def handle(args, request, response):
    if "start" not in args:
        raise HttpError(400, "Missing mandatory argument 'start'")
    if "end" not in args:
        raise HttpError(400, "Missing mandatory argument 'end'")

    start = _parse_date(args["start"], "start")
    end = _parse_date(args["end"], "end")

    # Whole number of days between the two dates.
    return abs(end - start).days
