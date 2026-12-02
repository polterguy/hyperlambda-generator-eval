import json
from datetime import date, datetime

from runtime import HttpError, path


def handle(args, request, response):
    after_value = args.get("after")
    if not isinstance(after_value, str):
        raise HttpError(400, "Missing or invalid 'after' date")

    try:
        after = date.fromisoformat(after_value)
    except ValueError:
        raise HttpError(400, "Invalid 'after' date; expected ISO 8601 format")

    events_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/events.json"
    )
    with open(events_path, "r", encoding="utf-8") as file:
        events = json.load(file)

    count = sum(
        1
        for event in events
        if date.fromisoformat(event["when"][:10]) > after
    )
    return {"count": count}
