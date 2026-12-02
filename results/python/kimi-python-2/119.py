from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "numbers" not in args:
        raise HttpError(400, "Missing mandatory argument: numbers")

    numbers = args["numbers"]
    if not isinstance(numbers, list):
        raise HttpError(400, "Argument 'numbers' must be a list of numeric values")

    total = 0
    for item in numbers:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise HttpError(400, "Every element of 'numbers' must be a numeric value")
        total += item

    return total
