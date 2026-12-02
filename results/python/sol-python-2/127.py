import math

from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list) or len(numbers) < 2:
        raise HttpError(400, "numbers must be a list of at least two numeric values")

    largest = second = None
    for value in numbers:
        if type(value) not in (int, float) or (
            isinstance(value, float) and not math.isfinite(value)
        ):
            raise HttpError(400, "numbers must contain only finite numeric values")

        if largest is None or value > largest:
            second, largest = largest, value
        elif value < largest and (second is None or value > second):
            second = value

    if second is None:
        raise HttpError(400, "numbers must contain at least two distinct values")
    return second
