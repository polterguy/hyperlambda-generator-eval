from runtime import HttpError

def handle(args, request, response):
    if "line" not in args:
        raise HttpError(400, "Missing mandatory argument: line")
    line = args["line"]
    if not isinstance(line, str):
        raise HttpError(400, "Argument 'line' must be a string")
    return line.split(",")
