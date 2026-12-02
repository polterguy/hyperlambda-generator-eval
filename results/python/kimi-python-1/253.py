from runtime import HttpError


def handle(args, request, response):
    report_id = args.get("id")
    if not isinstance(report_id, str):
        raise HttpError(400, "Missing or invalid mandatory argument: id")

    response.headers["X-Report-Id"] = report_id
    return {"ok": True}
