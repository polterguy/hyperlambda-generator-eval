from datetime import datetime, timezone


def handle(args, request, response):
    dt = datetime.fromtimestamp(1700000000, tz=timezone.utc)
    return dt.strftime("%Y-%m-%d %H:%M:%S")
