from runtime import HttpError


def handle(args, request, response):
    number = args.get("number")
    if isinstance(number, bool) or not isinstance(number, int):
        raise HttpError(400, "number must be an integer")
    return number % 2 == 0
