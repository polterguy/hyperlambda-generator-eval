from runtime import HttpError


def handle(args, request, response):
    if "number" not in args:
        raise HttpError(400, "Missing mandatory argument: number")

    number = args["number"]
    if isinstance(number, bool) or not isinstance(number, int):
        raise HttpError(400, "Argument 'number' must be an integer")

    return number % 2 == 0
