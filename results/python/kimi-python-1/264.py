from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    code = args.get("code")
    if not isinstance(code, str):
        raise HttpError(400, 'Argument "code" is mandatory and must be a string.')
    return code.lstrip("0").rstrip("-")
