from runtime import HttpError


def handle(args, request, response):
    code = args.get("code")
    if not isinstance(code, str):
        raise HttpError(400, "A string argument named 'code' is required.")
    return code.lstrip("0").rstrip("-")
