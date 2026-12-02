from datetime import date
import re

from runtime import HttpError


def handle(args, request, response):
    value = args.get("when")
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise HttpError(400, "when must be a date in YYYY-MM-DD format")

    try:
        when = date.fromisoformat(value)
    except ValueError:
        raise HttpError(400, "when must be a valid calendar date") from None

    return f"{when.day:02d}.{when.month:02d}.{when.year:04d}"
