from datetime import date
from runtime import HttpError


def handle(args, request, response):
    dates = {}
    for name in ("start", "end"):
        value = args.get(name)
        if not isinstance(value, str):
            raise HttpError(400, f"{name} must be an ISO 8601 date")
        try:
            dates[name] = date.fromisoformat(value)
        except ValueError:
            raise HttpError(400, f"{name} must be an ISO 8601 date")

    return (dates["end"] - dates["start"]).days
