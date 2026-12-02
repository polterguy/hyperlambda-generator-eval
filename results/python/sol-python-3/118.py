from datetime import date

from runtime import HttpError


def handle(args, request, response):
    def read_date(name):
        if name not in args:
            raise HttpError(400, f"Missing required argument: {name}")
        try:
            return date.fromisoformat(args[name])
        except (TypeError, ValueError):
            raise HttpError(400, f"{name} must be an ISO 8601 date") from None

    start = read_date("start")
    end = read_date("end")
    return (end - start).days
