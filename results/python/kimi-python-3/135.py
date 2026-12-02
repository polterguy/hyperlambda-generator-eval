from datetime import datetime, date, time, timezone

from runtime import HttpError


def handle(args, request, response):
    raw = args.get("date")
    if raw is None:
        raise HttpError(400, "Missing mandatory argument: date")

    if isinstance(raw, (datetime, date)):
        parsed = raw.date() if isinstance(raw, datetime) else raw
    elif isinstance(raw, str):
        try:
            parsed = date.fromisoformat(raw.strip())
        except ValueError:
            try:
                parsed = datetime.fromisoformat(raw.strip()).date()
            except ValueError:
                raise HttpError(400, "Invalid date: expected an ISO 8601 date string")
    else:
        raise HttpError(400, "Invalid date: expected an ISO 8601 date string")

    epoch = int(datetime.combine(parsed, time.min, tzinfo=timezone.utc).timestamp())
    return epoch
