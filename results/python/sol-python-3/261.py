from datetime import date, datetime

from runtime import HttpError


def handle(args, request, response):
    value = args.get("when")
    if not isinstance(value, str):
        raise HttpError(400, "The 'when' argument is required and must be an ISO 8601 date.")

    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        try:
            parsed = datetime.fromisoformat(value).date()
        except ValueError:
            raise HttpError(400, "The 'when' argument must be an ISO 8601 date.") from None

    return f"{parsed.day:02d}.{parsed.month:02d}.{parsed.year:04d}"
