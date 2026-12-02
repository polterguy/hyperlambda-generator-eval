import json
from datetime import datetime

from runtime import HttpError, path

EVENTS_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/events.json"


def handle(args, request, response):
    after = args.get("after")
    if after is None:
        raise HttpError(400, "Missing required argument 'after'")
    if not isinstance(after, str):
        raise HttpError(400, "Argument 'after' must be an ISO 8601 date string")

    try:
        after_date = datetime.fromisoformat(after.strip()).date()
    except ValueError:
        raise HttpError(400, "Argument 'after' is not a valid ISO 8601 date")

    with open(path(EVENTS_FILE), "r", encoding="utf-8") as f:
        events = json.load(f)

    count = 0
    for event in events:
        when = event.get("when") if isinstance(event, dict) else None
        if not isinstance(when, str):
            continue
        try:
            when_date = datetime.fromisoformat(when).date()
        except ValueError:
            continue
        if when_date > after_date:
            count += 1

    return {"count": count}
