from runtime import HttpError


def handle(args, request, response):
    report_id = args.get("id")
    if not isinstance(report_id, str):
        raise HttpError(400, "id is required and must be a string")

    if any((ord(c) < 32 and c != "\t") or ord(c) == 127 or ord(c) > 255
           for c in report_id):
        raise HttpError(400, "id is not a valid HTTP header value")

    response.headers["X-Report-Id"] = report_id
    return {"ok": True}
