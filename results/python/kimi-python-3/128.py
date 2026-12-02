from itertools import accumulate

from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "numbers" not in args:
        raise HttpError(400, "Missing mandatory argument: numbers")

    numbers = args["numbers"]
    if not isinstance(numbers, list):
        raise HttpError(400, "Argument 'numbers' must be a list of numeric values")

    for index, value in enumerate(numbers):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HttpError(400, f"Element at index {index} is not a numeric value")

    return list(accumulate(numbers))
