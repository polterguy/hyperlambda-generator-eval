from datetime import datetime

from runtime import HttpError


def handle(args, request, response):
    value = args.get("start")
    if not isinstance(value, str):
        raise HttpError(400, "start is required and must be an ISO 8601 date.")

    try:
        start = datetime.fromisoformat(value)
    except ValueError:
        raise HttpError(400, "start must be an ISO 8601 date.") from None

    if start.replace(tzinfo=None) < datetime(2026, 1, 1):
        raise HttpError(400, "start must be on or after 2026-01-01T00:00:00.")

    return {"start": start.date().isoformat()}
