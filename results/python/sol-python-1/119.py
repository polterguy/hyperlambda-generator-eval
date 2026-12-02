import math

from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list):
        raise HttpError(400, "numbers must be a list of numeric values")

    for number in numbers:
        if type(number) not in (int, float) or (
            type(number) is float and not math.isfinite(number)
        ):
            raise HttpError(400, "numbers must contain only finite numeric values")

    return sum(numbers)
