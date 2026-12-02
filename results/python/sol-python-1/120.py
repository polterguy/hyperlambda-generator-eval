import math

from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list) or not numbers:
        raise HttpError(400, "numbers must be a non-empty list of numeric values")

    for value in numbers:
        if type(value) is int:
            continue
        if type(value) is not float or not math.isfinite(value):
            raise HttpError(400, "numbers must contain only finite numeric values")

    return max(numbers)
