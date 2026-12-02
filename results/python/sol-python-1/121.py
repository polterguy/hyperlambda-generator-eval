import math
from fractions import Fraction

from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list) or not numbers:
        raise HttpError(400, "numbers must be a non-empty list of numeric values")

    for value in numbers:
        if type(value) not in (int, float) or (
            type(value) is float and not math.isfinite(value)
        ):
            raise HttpError(400, "numbers must contain only finite numeric values")

    ordered = sorted(numbers)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]

    average = (Fraction(ordered[middle - 1]) + Fraction(ordered[middle])) / 2
    if average.denominator == 1:
        return average.numerator
    try:
        return float(average)
    except OverflowError:
        raise HttpError(400, "the median is outside the supported numeric range") from None
