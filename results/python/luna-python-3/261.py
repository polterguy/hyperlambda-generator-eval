from datetime import date, datetime

from runtime import HttpError


def handle(args, request, response):
    value = args.get("when")
    if not isinstance(value, str):
        raise HttpError(400, "Missing or invalid 'when' argument")

    try:
        try:
            parsed = date.fromisoformat(value)
        except ValueError:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise HttpError(400, "Invalid ISO 8601 date")

    return parsed.strftime("%d.%m.%Y")
