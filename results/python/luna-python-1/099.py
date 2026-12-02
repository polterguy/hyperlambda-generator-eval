import json
from datetime import date, datetime

from runtime import HttpError, path


def _parse_date(value):
    if not isinstance(value, str):
        raise ValueError("Expected an ISO 8601 date string")
    try:
        return date.fromisoformat(value)
    except ValueError:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()


def handle(args, request, response):
    if "after" not in args:
        raise HttpError(400, "Missing required argument: after")

    try:
        after = _parse_date(args["after"])
    except (TypeError, ValueError):
        raise HttpError(400, "Invalid after date")

    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/events.json"), encoding="utf-8") as file:
        events = json.load(file)

    count = sum(
        1
        for event in events
        if _parse_date(event["when"]) > after
    )
    return {"count": count}
