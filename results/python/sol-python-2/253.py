from runtime import HttpError


def handle(args, request, response):
    report_id = args.get("id")
    if not isinstance(report_id, str):
        raise HttpError(400, "id is required and must be a string.")
    if any(ord(char) < 32 or ord(char) == 127 for char in report_id):
        raise HttpError(400, "id contains an invalid HTTP header character.")

    response.headers["X-Report-Id"] = report_id
    return {"ok": True}
