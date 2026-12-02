from runtime import HttpError

_MESSAGES = {
    200: "OK",
    404: "Not Found",
    500: "Server Error",
}


def handle(args, request, response):
    if "code" not in args:
        raise HttpError(400, "Missing mandatory argument: code")

    code = args["code"]
    if isinstance(code, bool) or not isinstance(code, int):
        raise HttpError(400, "Argument 'code' must be an integer")

    return _MESSAGES.get(code, "Unknown")
