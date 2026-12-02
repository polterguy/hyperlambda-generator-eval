from datetime import date, timedelta

from runtime import HttpError


def handle(args, request, response):
    start = args.get("start")
    days = args.get("days")

    if not isinstance(start, str):
        raise HttpError(400, "start must be an ISO 8601 date.")
    if type(days) is not int:
        raise HttpError(400, "days must be an integer.")

    try:
        start_date = date.fromisoformat(start)
    except ValueError:
        raise HttpError(400, "start must be an ISO 8601 date.") from None

    try:
        due = start_date + timedelta(days=days)
    except OverflowError:
        raise HttpError(400, "The resulting date is out of range.") from None

    return {"due": due.isoformat()}
