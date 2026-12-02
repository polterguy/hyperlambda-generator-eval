from datetime import datetime

from runtime import HttpError


def handle(args, request, response):
    dates = {}

    for name in ("start", "end"):
        value = args.get(name)
        if not isinstance(value, str):
            raise HttpError(400, f"'{name}' is required and must be an ISO 8601 date")

        try:
            dates[name] = datetime.fromisoformat(value.replace("Z", "+00:00")).date()
        except ValueError:
            raise HttpError(400, f"'{name}' must be a valid ISO 8601 date")

    return (dates["end"] - dates["start"]).days
