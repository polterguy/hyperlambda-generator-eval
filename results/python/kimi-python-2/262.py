from datetime import date, timedelta

from runtime import HttpError


def handle(args, request, response):
    if "start" not in args:
        raise HttpError(400, "missing mandatory argument: start")
    start_raw = args["start"]
    if not isinstance(start_raw, str):
        raise HttpError(400, "argument 'start' must be an ISO 8601 date string")
    try:
        start = date.fromisoformat(start_raw)
    except ValueError:
        raise HttpError(400, "argument 'start' is not a valid ISO 8601 date")

    if "days" not in args:
        raise HttpError(400, "missing mandatory argument: days")
    days = args["days"]
    if isinstance(days, bool) or not isinstance(days, int):
        raise HttpError(400, "argument 'days' must be an integer")

    due = start + timedelta(days=days)
    return {"due": due.strftime("%Y-%m-%d")}
