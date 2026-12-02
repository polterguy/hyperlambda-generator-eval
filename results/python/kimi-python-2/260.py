from datetime import datetime, timezone

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    timestamp = 1700000000
    dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
    return dt.strftime("%Y-%m-%d %H:%M:%S")
