import json
from datetime import datetime

from runtime import HttpError, path


EVENTS_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/events.json"


def _parse_iso(value):
    """Parse an ISO 8601 date or datetime string into a date."""
    try:
        return datetime.fromisoformat(value).date()
    except (ValueError, TypeError):
        return None


def handle(args, request, response):
    after = args.get("after")
    if after is None:
        raise HttpError(400, "Missing required argument: after")
    if not isinstance(after, str):
        raise HttpError(400, "Invalid 'after' argument: must be an ISO 8601 date string")

    after_date = _parse_iso(after)
    if after_date is None:
        raise HttpError(400, "Invalid 'after' argument: must be an ISO 8601 date string")

    try:
        with open(path(EVENTS_FILE), "r", encoding="utf-8") as f:
            events = json.load(f)
    except FileNotFoundError:
        raise HttpError(500, "Events file not found")
    except json.JSONDecodeError:
        raise HttpError(500, "Events file is not valid JSON")

    if not isinstance(events, list):
        raise HttpError(500, "Events file must contain a JSON array")

    count = 0
    for event in events:
        if not isinstance(event, dict):
            continue
        when = event.get("when")
        if not isinstance(when, str):
            continue
        when_date = _parse_iso(when)
        if when_date is None:
            continue
        if when_date > after_date:
            count += 1

    return {"count": count}
