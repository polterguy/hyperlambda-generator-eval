from datetime import datetime, timezone

from runtime import HttpError

MIN_START = datetime(2026, 1, 1)


def handle(args, request, response):
    value = args.get("start")
    if not isinstance(value, str):
        raise HttpError(400, "start is required and must be an ISO 8601 date or datetime")

    try:
        start = datetime.fromisoformat(value)
        if not value.isascii() or any(c not in "0123456789-WTtZz+:., " for c in value):
            raise ValueError
    except ValueError:
        raise HttpError(400, "start must be an ISO 8601 date or datetime") from None

    minimum = MIN_START if start.tzinfo is None else MIN_START.replace(tzinfo=timezone.utc)
    if start < minimum:
        raise HttpError(400, "start must be on or after 2026-01-01T00:00:00")

    return {"start": start.date().isoformat()}
