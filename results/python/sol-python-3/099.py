import json
from datetime import date, datetime

from runtime import HttpError, path


def handle(args, request, response):
    after = args.get("after")
    if not isinstance(after, str):
        raise HttpError(400, "'after' must be an ISO 8601 date.")
    try:
        cutoff = date.fromisoformat(after)
    except ValueError:
        raise HttpError(400, "'after' must be an ISO 8601 date.") from None

    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/events.json"),
        encoding="utf-8",
    ) as file:
        events = json.load(file)

    return {
        "count": sum(
            datetime.fromisoformat(event["when"]).date() > cutoff
            for event in events
        )
    }
