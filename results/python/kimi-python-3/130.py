from runtime import HttpError, path, virtual, db_path, log


_MESSAGES = {
    200: "OK",
    404: "Not Found",
    500: "Server Error",
}


def handle(args, request, response):
    if not isinstance(args, dict) or "code" not in args:
        raise HttpError(400, "Missing mandatory argument: code")

    code = args["code"]
    if isinstance(code, bool) or not isinstance(code, int):
        raise HttpError(400, "Argument 'code' must be an integer")

    return _MESSAGES.get(code, "Unknown")
