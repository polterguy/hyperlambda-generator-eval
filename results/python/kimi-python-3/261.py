from runtime import HttpError
from dateutil import parser as date_parser


def handle(args, request, response):
    when = args.get("when")
    if when is None:
        raise HttpError(400, "Missing mandatory argument: when")
    if not isinstance(when, str) or not when.strip():
        raise HttpError(400, "Argument 'when' must be an ISO 8601 date string")
    try:
        parsed = date_parser.parse(when)
    except (ValueError, OverflowError, TypeError):
        raise HttpError(400, "Argument 'when' is not a valid ISO 8601 date: " + when)
    return parsed.strftime("%d.%m.%Y")
