from itertools import accumulate
from math import isfinite

from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list):
        raise HttpError(400, "numbers is required and must be an array.")

    for value in numbers:
        if type(value) not in (int, float) or (
            type(value) is float and not isfinite(value)
        ):
            raise HttpError(400, "numbers must contain only finite numeric values.")

    try:
        totals = list(accumulate(numbers))
    except OverflowError:
        raise HttpError(400, "A running total exceeds the supported numeric range.") from None

    if any(type(total) is float and not isfinite(total) for total in totals):
        raise HttpError(400, "A running total exceeds the supported numeric range.")

    return totals
