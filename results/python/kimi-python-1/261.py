from datetime import date, datetime

from runtime import HttpError


def handle(args, request, response):
    when = args.get("when")
    if when is None:
        raise HttpError(400, "Missing mandatory argument: when")
    if not isinstance(when, str):
        raise HttpError(400, "Argument 'when' must be an ISO 8601 date string")

    parsed = None
    try:
        parsed = date.fromisoformat(when)
    except ValueError:
        try:
            parsed = datetime.fromisoformat(when).date()
        except ValueError:
            pass

    if parsed is None:
        raise HttpError(400, "Argument 'when' is not a valid ISO 8601 date")

    return parsed.strftime("%d.%m.%Y")
