from datetime import date, datetime

from runtime import HttpError


def handle(args, request, response):
    when = args.get("when")
    if not isinstance(when, str) or not when:
        raise HttpError(400, "A valid 'when' date is required")

    try:
        try:
            parsed = datetime.fromisoformat(when.replace("Z", "+00:00")).date()
        except ValueError:
            parsed = date.fromisoformat(when)
    except ValueError:
        raise HttpError(400, "'when' must be an ISO 8601 date")

    return parsed.strftime("%d.%m.%Y")
