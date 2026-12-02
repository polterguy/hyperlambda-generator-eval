from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "number" not in args:
        raise HttpError(400, "Missing mandatory argument: number")

    number = args["number"]
    if not isinstance(number, int) or isinstance(number, bool):
        raise HttpError(400, "Argument 'number' must be an integer")

    return number % 2 == 0
