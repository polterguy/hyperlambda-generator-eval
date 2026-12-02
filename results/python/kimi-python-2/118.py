from datetime import datetime

from runtime import HttpError


def _parse_date(value, name):
    if not isinstance(value, str):
        raise HttpError(400, f"Argument '{name}' must be an ISO 8601 date string.")
    try:
        return datetime.fromisoformat(value.strip())
    except ValueError:
        raise HttpError(400, f"Argument '{name}' is not a valid ISO 8601 date: {value!r}")


def handle(args, request, response):
    start = args.get("start")
    end = args.get("end")

    if start is None:
        raise HttpError(400, "Missing mandatory argument 'start'.")
    if end is None:
        raise HttpError(400, "Missing mandatory argument 'end'.")

    start_dt = _parse_date(start, "start")
    end_dt = _parse_date(end, "end")

    try:
        delta = end_dt - start_dt
    except TypeError:
        raise HttpError(
            400,
            "Arguments 'start' and 'end' must both be either timezone-aware or timezone-naive.",
        )

    return int(abs(delta.total_seconds()) // 86400)
