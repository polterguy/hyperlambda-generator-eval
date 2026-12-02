from datetime import date, datetime, timedelta

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Invalid arguments: expected a JSON object")

    if "start" not in args:
        raise HttpError(400, "Missing mandatory argument: start")
    if "days" not in args:
        raise HttpError(400, "Missing mandatory argument: days")

    start_raw = args["start"]
    days_raw = args["days"]

    if isinstance(days_raw, bool) or not isinstance(days_raw, int):
        raise HttpError(400, "Invalid argument: days must be an integer")
    days = days_raw

    if not isinstance(start_raw, str):
        raise HttpError(400, "Invalid argument: start must be an ISO 8601 date string")
    try:
        start = date.fromisoformat(start_raw)
    except ValueError:
        try:
            start = datetime.fromisoformat(start_raw).date()
        except ValueError:
            raise HttpError(400, "Invalid argument: start must be a valid ISO 8601 date")

    due = start + timedelta(days=days)

    return {"due": due.isoformat()}
