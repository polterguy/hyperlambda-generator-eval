from runtime import HttpError


def handle(args, request, response):
    if "id" not in args:
        raise HttpError(400, "Missing mandatory argument: id")
    report_id = args["id"]
    if not isinstance(report_id, str):
        raise HttpError(400, "Argument 'id' must be a string")

    response.headers["X-Report-Id"] = report_id

    return {"ok": True}
