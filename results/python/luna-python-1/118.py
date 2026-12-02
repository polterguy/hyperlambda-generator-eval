from datetime import date, datetime

from runtime import HttpError


def handle(args, request, response):
    def parse_date(name):
        value = args.get(name)
        if not isinstance(value, str):
            raise HttpError(400, f"'{name}' must be an ISO 8601 date")
        try:
            try:
                return date.fromisoformat(value)
            except ValueError:
                return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
        except ValueError:
            raise HttpError(400, f"'{name}' must be an ISO 8601 date")

    start = parse_date("start")
    end = parse_date("end")
    return (end - start).days
