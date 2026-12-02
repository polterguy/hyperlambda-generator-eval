from datetime import date

from runtime import HttpError


def _get_date(args, name):
    value = args.get(name)
    if not isinstance(value, str):
        raise HttpError(400, f"{name} is required and must be an ISO 8601 date.")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise HttpError(400, f"{name} must be a valid ISO 8601 date.") from None


def handle(args, request, response):
    start = _get_date(args, "start")
    end = _get_date(args, "end")
    return (end - start).days
