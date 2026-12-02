from runtime import HttpError

_MESSAGES = {
    200: "OK",
    404: "Not Found",
    500: "Server Error",
}


def handle(args, request, response):
    if "code" not in args:
        raise HttpError(400, "missing mandatory argument: code")

    code = args["code"]

    # Reject booleans (they are ints in Python) and non-integer values.
    if isinstance(code, bool):
        raise HttpError(400, "argument 'code' must be an integer")
    if isinstance(code, str):
        try:
            code = int(code.strip())
        except ValueError:
            raise HttpError(400, "argument 'code' must be an integer")
    if not isinstance(code, int):
        raise HttpError(400, "argument 'code' must be an integer")

    return _MESSAGES.get(code, "Unknown")
