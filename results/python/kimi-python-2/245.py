from datetime import datetime, timezone

from runtime import HttpError

MIN_START = datetime(2026, 1, 1)


def handle(args, request, response):
    if not isinstance(args, dict) or "start" not in args:
        raise HttpError(400, "Missing mandatory argument: start")

    raw = args["start"]
    if not isinstance(raw, str):
        raise HttpError(400, "Argument 'start' must be an ISO 8601 date string")

    try:
        start = datetime.fromisoformat(raw)
    except ValueError:
        raise HttpError(400, "Argument 'start' is not a valid ISO 8601 date")

    if start.tzinfo is not None:
        start = start.astimezone(timezone.utc).replace(tzinfo=None)

    if start < MIN_START:
        raise HttpError(400, "Argument 'start' must be on or after 2026-01-01T00:00:00")

    return {"start": start.strftime("%Y-%m-%d")}
