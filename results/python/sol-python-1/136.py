from datetime import date, timedelta

from runtime import HttpError


def handle(args, request, response):
    date_value = args.get("date")
    if not isinstance(date_value, str):
        raise HttpError(400, "date is required and must be an ISO 8601 date.")

    try:
        start = date.fromisoformat(date_value)
    except ValueError:
        raise HttpError(400, "date must be an ISO 8601 date.") from None

    days = args.get("days")
    if type(days) is not int:
        raise HttpError(400, "days is required and must be an integer.")

    try:
        return (start + timedelta(days=days)).isoformat()
    except OverflowError:
        raise HttpError(400, "The resulting date is outside the supported range.") from None
