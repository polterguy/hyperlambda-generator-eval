from datetime import date

from runtime import HttpError

EPOCH = date(1970, 1, 1)


def handle(args, request, response):
    value = args.get("date")
    if not isinstance(value, str):
        raise HttpError(400, "date is required and must be an ISO 8601 date")

    try:
        day = date.fromisoformat(value)
    except ValueError:
        raise HttpError(400, "date must be a valid ISO 8601 date") from None

    # Interpret a date without a time as midnight UTC.
    return (day - EPOCH).days * 86_400
