from runtime import HttpError


def handle(args, request, response):
    number = args.get("number")
    if type(number) is not int:
        raise HttpError(400, "number is required and must be an integer")
    return number % 2 == 0
