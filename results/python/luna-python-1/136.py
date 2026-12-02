from datetime import date, timedelta

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    value = args.get("date")
    if not isinstance(value, str):
        raise HttpError(400, "date is required and must be an ISO 8601 date")

    try:
        start = date.fromisoformat(value)
    except ValueError:
        raise HttpError(400, "date must be an ISO 8601 date") from None

    days = args.get("days")
    if isinstance(days, bool) or not isinstance(days, int):
        raise HttpError(400, "days is required and must be an integer")

    try:
        return (start + timedelta(days=days)).isoformat()
    except OverflowError:
        raise HttpError(400, "resulting date is out of range") from None
