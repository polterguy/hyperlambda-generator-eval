import json
from datetime import datetime

from runtime import HttpError, path


def _as_date(value):
    if not isinstance(value, str):
        raise ValueError("Expected an ISO 8601 date")
    text = value[:-1] + "+00:00" if value.endswith("Z") else value
    return datetime.fromisoformat(text).date()


def handle(args, request, response):
    if "after" not in args:
        raise HttpError(400, "Missing required argument: after")

    try:
        after = _as_date(args["after"])
    except (TypeError, ValueError):
        raise HttpError(400, "Invalid after date")

    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/events.json"), encoding="utf-8") as file:
        events = json.load(file)

    count = sum(1 for event in events if _as_date(event["when"]) > after)
    return {"count": count}
