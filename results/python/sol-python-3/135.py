from datetime import date

from runtime import HttpError

EPOCH = date(1970, 1, 1)


def handle(args, request, response):
    if "date" not in args:
        raise HttpError(400, "The date argument is required.")

    value = args["date"]
    if not isinstance(value, str):
        raise HttpError(400, "The date argument must be an ISO 8601 date.")

    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise HttpError(400, "The date argument must be an ISO 8601 date.") from None

    return (parsed - EPOCH).days * 86_400
