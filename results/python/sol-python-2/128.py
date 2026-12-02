import math

from runtime import HttpError


def handle(args, request, response):
    if "numbers" not in args:
        raise HttpError(400, "numbers is required")

    numbers = args["numbers"]
    if not isinstance(numbers, list):
        raise HttpError(400, "numbers must be a list of finite numeric values")

    totals = []
    total = 0
    for index, value in enumerate(numbers):
        if type(value) not in (int, float) or (
            isinstance(value, float) and not math.isfinite(value)
        ):
            raise HttpError(400, f"numbers[{index}] must be a finite numeric value")

        try:
            total += value
        except OverflowError:
            raise HttpError(422, f"Running total at index {index} is out of range") from None
        if isinstance(total, float) and not math.isfinite(total):
            raise HttpError(422, f"Running total at index {index} is out of range")

        totals.append(total)

    return totals
