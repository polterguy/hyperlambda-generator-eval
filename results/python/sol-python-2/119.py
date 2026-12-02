import math

from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list) or any(
        type(value) not in (int, float)
        or (type(value) is float and not math.isfinite(value))
        for value in numbers
    ):
        raise HttpError(400, "numbers must be a list of finite numeric values")

    try:
        total = sum(numbers)
    except OverflowError:
        raise HttpError(400, "The sum is outside the supported numeric range") from None

    if isinstance(total, float) and not math.isfinite(total):
        raise HttpError(400, "The sum is outside the supported numeric range")

    return total
