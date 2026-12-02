from datetime import date, datetime, timedelta

from runtime import HttpError


def handle(args, request, response):
    if "start" not in args:
        raise HttpError(400, "Missing required argument: start")
    if "days" not in args:
        raise HttpError(400, "Missing required argument: days")

    start = args["start"]
    if not isinstance(start, str):
        raise HttpError(400, "start must be an ISO 8601 date")

    try:
        try:
            start_date = date.fromisoformat(start)
        except ValueError:
            start_date = datetime.fromisoformat(start).date()
    except ValueError:
        raise HttpError(400, "start must be an ISO 8601 date")

    days = args["days"]
    if isinstance(days, bool) or not isinstance(days, int):
        raise HttpError(400, "days must be an integer")

    return {"due": (start_date + timedelta(days=days)).strftime("%Y-%m-%d")}
