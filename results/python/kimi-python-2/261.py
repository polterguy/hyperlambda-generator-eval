from datetime import datetime

from runtime import HttpError


def handle(args, request, response):
    when = args.get("when")
    if when is None:
        raise HttpError(400, "Missing mandatory argument: when")
    if not isinstance(when, str):
        raise HttpError(400, "Argument 'when' must be an ISO 8601 date string")
    try:
        parsed = datetime.fromisoformat(when)
    except ValueError:
        raise HttpError(400, "Argument 'when' is not a valid ISO 8601 date")
    return parsed.strftime("%d.%m.%Y")
