from datetime import date, timedelta

from runtime import HttpError


def handle(args, request, response):
    raw_date = args.get("date")
    if not isinstance(raw_date, str):
        raise HttpError(400, "date must be an ISO 8601 date")
    try:
        start = date.fromisoformat(raw_date)
    except ValueError:
        raise HttpError(400, "date must be an ISO 8601 date") from None

    days = args.get("days")
    if type(days) is not int:
        raise HttpError(400, "days must be an integer")

    try:
        return (start + timedelta(days=days)).isoformat()
    except OverflowError:
        raise HttpError(400, "The resulting date is out of range") from None
