from runtime import HttpError


def handle(args, request, response):
    report_id = args.get("id")
    if not isinstance(report_id, str) or "\r" in report_id or "\n" in report_id:
        raise HttpError(400, "A valid string id is required")

    response.headers["X-Report-Id"] = report_id
    return {"ok": True}
