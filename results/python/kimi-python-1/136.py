from datetime import date, timedelta

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Arguments must be a JSON object")

    if "date" not in args:
        raise HttpError(400, "Missing mandatory argument: date")
    if "days" not in args:
        raise HttpError(400, "Missing mandatory argument: days")

    raw_date = args["date"]
    raw_days = args["days"]

    if not isinstance(raw_date, str):
        raise HttpError(400, "Argument 'date' must be an ISO 8601 date string")
    try:
        parsed_date = date.fromisoformat(raw_date)
    except ValueError:
        raise HttpError(400, "Argument 'date' is not a valid ISO 8601 date")

    if isinstance(raw_days, bool) or not isinstance(raw_days, int):
        raise HttpError(400, "Argument 'days' must be an integer")

    result = parsed_date + timedelta(days=raw_days)

    log("info", "Shifted date", date=raw_date, days=raw_days, result=result.isoformat())

    return result.isoformat()
