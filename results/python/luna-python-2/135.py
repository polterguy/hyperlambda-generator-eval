from datetime import date, datetime, timezone

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    value = args.get("date")
    if not isinstance(value, str) or not value:
        raise HttpError(400, "date is required and must be an ISO 8601 date")

    try:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            parsed_date = date.fromisoformat(value)
            parsed = datetime(parsed_date.year, parsed_date.month, parsed_date.day)

        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        else:
            parsed = parsed.astimezone(timezone.utc)

        delta = parsed - datetime(1970, 1, 1, tzinfo=timezone.utc)
        total_microseconds = (
            (delta.days * 86400 + delta.seconds) * 1_000_000
            + delta.microseconds
        )
        timestamp = (
            total_microseconds // 1_000_000
            if total_microseconds >= 0
            else -((-total_microseconds) // 1_000_000)
        )
        return timestamp
    except (ValueError, OverflowError):
        raise HttpError(400, "date must be a valid ISO 8601 date")
