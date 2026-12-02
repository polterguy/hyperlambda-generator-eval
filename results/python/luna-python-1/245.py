from datetime import date, datetime, timezone

from runtime import HttpError


def handle(args, request, response):
    value = args.get("start")
    if not isinstance(value, str):
        raise HttpError(400, "start is required and must be a valid ISO 8601 date")

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        try:
            parsed_date = date.fromisoformat(value)
            parsed = datetime.combine(parsed_date, datetime.min.time())
        except ValueError:
            raise HttpError(400, "start must be a valid ISO 8601 date")

    comparable = parsed
    if comparable.tzinfo is None:
        comparable = comparable.replace(tzinfo=timezone.utc)

    if comparable < datetime(2026, 1, 1, tzinfo=timezone.utc):
        raise HttpError(400, "start must be on or after 2026-01-01T00:00:00")

    return {"start": parsed.strftime("%Y-%m-%d")}
