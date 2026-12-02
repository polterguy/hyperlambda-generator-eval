from datetime import date, datetime, time, timezone

from runtime import HttpError


def handle(args, request, response):
    value = args.get("start")
    if not isinstance(value, str) or not value:
        raise HttpError(400, "Missing or invalid start date")

    try:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            parsed_date = date.fromisoformat(value)
            parsed = datetime.combine(parsed_date, time.min)
    except ValueError:
        raise HttpError(400, "Invalid start date")

    threshold = datetime(2026, 1, 1, tzinfo=timezone.utc)
    comparable = parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)
    if comparable < threshold:
        raise HttpError(400, "Start date must be on or after 2026-01-01T00:00:00")

    return {"start": parsed.strftime("%Y-%m-%d")}
