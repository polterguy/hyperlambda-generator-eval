from datetime import datetime, timezone

def handle(args, request, response):
    return datetime.fromtimestamp(1700000000, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
