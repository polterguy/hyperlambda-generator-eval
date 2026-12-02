import math

from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list):
        raise HttpError(400, "numbers must be a list of numeric values")

    totals = []
    total = 0
    for index, value in enumerate(numbers):
        if type(value) not in (int, float) or (
            type(value) is float and not math.isfinite(value)
        ):
            raise HttpError(400, f"numbers[{index}] must be a finite number")

        try:
            total += value
        except OverflowError:
            raise HttpError(400, f"Running total at index {index} is too large")
        if type(total) is float and not math.isfinite(total):
            raise HttpError(400, f"Running total at index {index} is too large")

        totals.append(total)

    return totals
