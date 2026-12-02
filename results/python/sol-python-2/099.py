import json
from datetime import date, datetime

from runtime import HttpError, path


def handle(args, request, response):
    after_arg = args.get("after")
    if not isinstance(after_arg, str):
        raise HttpError(400, "The 'after' argument must be an ISO 8601 date.")
    try:
        after = date.fromisoformat(after_arg)
    except ValueError:
        raise HttpError(400, "The 'after' argument must be an ISO 8601 date.") from None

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
