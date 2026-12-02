from runtime import HttpError


def handle(args, request, response):
    if "numbers" not in args:
        raise HttpError(400, "Missing mandatory argument: numbers")

    numbers = args["numbers"]

    if not isinstance(numbers, list) or len(numbers) == 0:
        raise HttpError(400, "Argument 'numbers' must be a non-empty list of numeric values")

    for value in numbers:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HttpError(400, "Argument 'numbers' must contain only numeric values")

    return max(numbers)
