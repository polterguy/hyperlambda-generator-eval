import json

from dateutil import parser as date_parser

from runtime import HttpError, path, log

EVENTS_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/events.json"


def handle(args, request, response):
    after = args.get("after")
    if after is None:
        raise HttpError(400, "Missing mandatory argument 'after'")
    if not isinstance(after, str):
        raise HttpError(400, "Argument 'after' must be an ISO 8601 date string")

    try:
        after_date = date_parser.isoparse(after).date()
    except (ValueError, OverflowError, TypeError):
        raise HttpError(400, "Argument 'after' is not a valid ISO 8601 date")

    try:
        with open(path(EVENTS_FILE), "r", encoding="utf-8") as f:
            events = json.load(f)
    except FileNotFoundError:
        raise HttpError(500, "Events file not found")
    except json.JSONDecodeError:
        raise HttpError(500, "Events file is not valid JSON")

    if not isinstance(events, list):
        raise HttpError(500, "Events file does not contain a JSON array")

    count = 0
    for event in events:
        when = event.get("when")
        if when is None:
            continue
        try:
            event_date = date_parser.isoparse(when).date()
        except (ValueError, OverflowError, TypeError):
            log("debug", "Skipping event with unparseable 'when'", when=when)
            continue
        if event_date > after_date:
            count += 1

    return {"count": count}
