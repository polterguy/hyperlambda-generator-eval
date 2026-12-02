from runtime import HttpError


def handle(args, request, response):
    line = args.get("line")
    if not isinstance(line, str):
        raise HttpError(400, "The 'line' argument is required and must be a string.")
    return line.split(",")
