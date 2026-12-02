from runtime import HttpError


def handle(args, request, response):
    code = args.get("code")
    if not isinstance(code, str):
        raise HttpError(400, '"code" must be a string')
    return code.lstrip("0").rstrip("-")
