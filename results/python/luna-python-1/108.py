from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    line = args.get("line")
    if not isinstance(line, str):
        raise HttpError(400, "line must be a string")
    return line.split(",")
