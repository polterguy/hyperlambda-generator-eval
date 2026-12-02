from datetime import datetime, timedelta

from runtime import HttpError


def handle(args, request, response):
    start = args.get("start")
    days = args.get("days")

    if not isinstance(start, str):
        raise HttpError(400, "start must be an ISO 8601 date")

    if isinstance(days, bool) or not isinstance(days, int):
        raise HttpError(400, "days must be an integer")

    try:
        parsed = datetime.fromisoformat(start.replace("Z", "+00:00"))
        due = parsed + timedelta(days=days)
    except (ValueError, OverflowError):
        raise HttpError(400, "Invalid start date or days value")

    return {"due": due.strftime("%Y-%m-%d")}
