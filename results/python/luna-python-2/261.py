from datetime import date, datetime

from dateutil.parser import isoparse
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    when = args.get("when")
    if not isinstance(when, str) or not when.strip():
        raise HttpError(400, "Missing or invalid 'when' argument")

    try:
        parsed = isoparse(when)
    except (ValueError, TypeError, OverflowError):
        raise HttpError(400, "Invalid ISO 8601 date")

    return parsed.strftime("%d.%m.%Y")
