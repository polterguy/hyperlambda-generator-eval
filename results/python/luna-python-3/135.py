from datetime import date, datetime, time, timezone

from runtime import HttpError


def handle(args, request, response):
    value = args.get("date")
    if not isinstance(value, str) or not value:
        raise HttpError(400, "A valid date is required")

    try:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            parsed = datetime.combine(date.fromisoformat(value), time.min)

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        parsed = parsed.astimezone(timezone.utc)

        delta = parsed - datetime(1970, 1, 1, tzinfo=timezone.utc)
        return delta.days * 86400 + delta.seconds
    except (ValueError, OverflowError):
        raise HttpError(400, "A valid date is required")
