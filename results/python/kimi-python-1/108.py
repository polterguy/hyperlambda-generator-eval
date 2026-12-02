from runtime import HttpError


def handle(args, request, response):
    line = args.get("line")
    if line is None:
        raise HttpError(400, "missing mandatory argument: line")
    if not isinstance(line, str):
        raise HttpError(400, "argument 'line' must be a string")
    return line.split(",")
