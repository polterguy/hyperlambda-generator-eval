from datetime import date, timedelta

from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Request body must be a JSON object.")

    if "date" not in args:
        raise HttpError(400, "Missing mandatory argument: date.")
    if "days" not in args:
        raise HttpError(400, "Missing mandatory argument: days.")

    raw_date = args["date"]
    raw_days = args["days"]

    if not isinstance(raw_date, str):
        raise HttpError(400, "Argument 'date' must be an ISO 8601 date string.")
    try:
        parsed_date = date.fromisoformat(raw_date)
    except ValueError:
        raise HttpError(400, f"Invalid date: {raw_date!r}. Expected ISO 8601 format (YYYY-MM-DD).")

    if isinstance(raw_days, bool) or not isinstance(raw_days, int):
        raise HttpError(400, "Argument 'days' must be an integer.")

    result = parsed_date + timedelta(days=raw_days)
    return result.isoformat()
