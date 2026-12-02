from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "number" not in args:
        raise HttpError(400, "Missing mandatory argument: number")

    number = args["number"]

    if isinstance(number, bool):
        raise HttpError(400, "Argument 'number' must be an integer")
    if isinstance(number, int):
        value = number
    elif isinstance(number, float) and number.is_integer():
        value = int(number)
    elif isinstance(number, str) and number.strip().lstrip("+-").isdigit():
        value = int(number.strip())
    else:
        raise HttpError(400, "Argument 'number' must be an integer")

    return value % 2 == 0
