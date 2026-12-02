from datetime import date, timedelta

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Invalid arguments")

    start = args.get("start")
    if start is None:
        raise HttpError(400, "Missing mandatory argument: start")
    if not isinstance(start, str):
        raise HttpError(400, "Argument 'start' must be an ISO 8601 date string")
    try:
        start_date = date.fromisoformat(start)
    except ValueError:
        raise HttpError(400, "Argument 'start' must be a valid ISO 8601 date")

    if "days" not in args:
        raise HttpError(400, "Missing mandatory argument: days")
    days = args["days"]
    if isinstance(days, bool) or not isinstance(days, int):
        raise HttpError(400, "Argument 'days' must be an integer")

    due_date = start_date + timedelta(days=days)
    return {"due": due_date.strftime("%Y-%m-%d")}
