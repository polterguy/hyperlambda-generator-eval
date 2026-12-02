from datetime import UTC, datetime


def handle(args, request, response):
    return datetime.fromtimestamp(1700000000, UTC).strftime("%Y-%m-%d %H:%M:%S")
