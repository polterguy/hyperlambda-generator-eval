from datetime import date, timedelta

from runtime import HttpError


def handle(args, request, response):
    if "date" not in args:
        raise HttpError(400, "Missing mandatory argument: date")
    if "days" not in args:
        raise HttpError(400, "Missing mandatory argument: days")

    raw_date = args["date"]
    if not isinstance(raw_date, str):
        raise HttpError(400, "Argument 'date' must be an ISO 8601 date string")
    try:
        start = date.fromisoformat(raw_date)
    except ValueError:
        raise HttpError(400, "Argument 'date' is not a valid ISO 8601 date: %s" % raw_date)

    days = args["days"]
    if isinstance(days, bool) or not isinstance(days, int):
        raise HttpError(400, "Argument 'days' must be an integer")

    result = start + timedelta(days=days)
    return result.isoformat()
