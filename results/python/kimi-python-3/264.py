from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict) or "code" not in args:
        raise HttpError(400, "Missing mandatory argument: code")

    code = args["code"]
    if not isinstance(code, str):
        raise HttpError(400, "Argument 'code' must be a string")

    return code.lstrip("0").rstrip("-")
