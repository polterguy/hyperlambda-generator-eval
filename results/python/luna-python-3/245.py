from datetime import date, datetime, timezone

from runtime import HttpError


def handle(args, request, response):
    value = args.get("start")
    if not isinstance(value, str) or not value:
        raise HttpError(400, "start is required and must be an ISO 8601 date")

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is not None:
            valid = parsed.astimezone(timezone.utc) >= datetime(
                2026, 1, 1, tzinfo=timezone.utc
            )
        else:
            valid = parsed >= datetime(2026, 1, 1)
        start_date = parsed.date()
    except ValueError:
        try:
            start_date = date.fromisoformat(value)
            valid = start_date >= date(2026, 1, 1)
        except ValueError:
            raise HttpError(400, "start must be a valid ISO 8601 date")

    if not valid:
        raise HttpError(400, "start must be on or after 2026-01-01T00:00:00")

    return {"start": start_date.strftime("%Y-%m-%d")}
