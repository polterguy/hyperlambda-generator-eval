from datetime import datetime, timezone

from runtime import HttpError

MIN_START = datetime(2026, 1, 1, 0, 0, 0)


def handle(args, request, response):
    raw = args.get("start")
    if raw is None:
        raise HttpError(400, "missing mandatory argument 'start'")
    if not isinstance(raw, str) or not raw.strip():
        raise HttpError(400, "argument 'start' must be an ISO 8601 date string")

    try:
        dt = datetime.fromisoformat(raw.strip())
    except ValueError:
        raise HttpError(400, "argument 'start' is not a valid ISO 8601 date")

    if dt.tzinfo is not None:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)

    if dt < MIN_START:
        raise HttpError(400, "argument 'start' must be on or after 2026-01-01T00:00:00")

    return {"start": dt.strftime("%Y-%m-%d")}
