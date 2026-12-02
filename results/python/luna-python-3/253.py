from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    report_id = args.get("id")
    if not isinstance(report_id, str):
        raise HttpError(400, "id must be a string")
    if "\r" in report_id or "\n" in report_id:
        raise HttpError(400, "id contains invalid characters")

    response.headers["X-Report-Id"] = report_id
    return {"ok": True}
