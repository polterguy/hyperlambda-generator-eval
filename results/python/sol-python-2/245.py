from datetime import datetime, timezone

from runtime import HttpError


def handle(args, request, response):
    value = args.get("start")
    if not isinstance(value, str):
        raise HttpError(400, "start is required and must be an ISO 8601 date or datetime.")

    try:
        start = datetime.fromisoformat(value)
        comparable = (
            start.replace(tzinfo=timezone.utc)
            if start.tzinfo is None
            else start.astimezone(timezone.utc)
        )
    except (ValueError, OverflowError):
        raise HttpError(400, "start must be a valid ISO 8601 date or datetime.") from None

    if comparable < datetime(2026, 1, 1, tzinfo=timezone.utc):
        raise HttpError(400, "start must be on or after 2026-01-01T00:00:00.")

    return {"start": start.date().isoformat()}
