from datetime import date, datetime, timedelta

from dateutil.parser import isoparse
from runtime import HttpError


def handle(args, request, response):
    start = args.get("start")
    if not isinstance(start, str) or not start:
        raise HttpError(400, "start must be a valid ISO 8601 date")

    days = args.get("days")
    if isinstance(days, bool) or not isinstance(days, int):
        raise HttpError(400, "days must be an integer")

    try:
        start_date = isoparse(start)
    except (TypeError, ValueError, OverflowError):
        raise HttpError(400, "start must be a valid ISO 8601 date")

    try:
        due = start_date + timedelta(days=days)
    except (OverflowError, ValueError):
        raise HttpError(400, "resulting date is out of range")

    return {"due": due.strftime("%Y-%m-%d")}
