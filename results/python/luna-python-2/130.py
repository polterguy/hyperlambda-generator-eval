from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    code = args.get("code")
    if isinstance(code, bool) or not isinstance(code, int):
        raise HttpError(400, "code must be an integer")

    return {
        200: "OK",
        404: "Not Found",
        500: "Server Error",
    }.get(code, "Unknown")
