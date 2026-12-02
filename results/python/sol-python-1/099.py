import json
from datetime import date, datetime

from runtime import HttpError, path


def handle(args, request, response):
    value = args.get("after")
    if not isinstance(value, str):
        raise HttpError(400, "'after' must be an ISO 8601 date.")
    try:
        after = date.fromisoformat(value)
    except ValueError:
        raise HttpError(400, "'after' must be an ISO 8601 date.") from None

    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/events.json"),
        encoding="utf-8",
    ) as file:
        events = json.load(file)

    return {
        "count": sum(
            datetime.fromisoformat(event["when"]).date() > after
            for event in events
        )
    }
