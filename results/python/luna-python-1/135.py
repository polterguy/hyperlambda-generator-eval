from datetime import date, datetime, time, timezone

from runtime import HttpError


def handle(args, request, response):
    value = args.get("date")
    if not isinstance(value, str) or not value.strip():
        raise HttpError(400, "A valid date is required")

    value = value.strip()
    try:
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            dt = datetime.combine(date.fromisoformat(value), time.min)

        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return int(dt.timestamp())
    except (ValueError, OverflowError, OSError):
        raise HttpError(400, "A valid date is required")
