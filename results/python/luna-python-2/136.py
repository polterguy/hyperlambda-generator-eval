from datetime import date, timedelta

from runtime import HttpError


def handle(args, request, response):
    if "date" not in args or "days" not in args:
        raise HttpError(400, "date and days are required")

    try:
        start = date.fromisoformat(args["date"])
    except (TypeError, ValueError):
        raise HttpError(400, "date must be a valid ISO 8601 date")

    days = args["days"]
    if isinstance(days, bool) or not isinstance(days, int):
        raise HttpError(400, "days must be an integer")

    try:
        return (start + timedelta(days=days)).isoformat()
    except OverflowError:
        raise HttpError(400, "resulting date is out of range")
