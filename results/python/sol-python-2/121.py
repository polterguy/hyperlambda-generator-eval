import math
from fractions import Fraction

from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list) or not numbers:
        raise HttpError(400, "numbers must be a non-empty list of finite numbers.")

    for value in numbers:
        if type(value) not in (int, float) or (
            isinstance(value, float) and not math.isfinite(value)
        ):
            raise HttpError(400, "numbers must contain only finite numbers.")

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
        # Averages of integers and binary floats have terminating decimals.
        whole, remainder = divmod(abs(average.numerator), average.denominator)
        digits = []
        while remainder:
            digit, remainder = divmod(remainder * 10, average.denominator)
            digits.append(str(digit))
        sign = "-" if average < 0 else ""
        return f"{sign}{whole}.{''.join(digits)}"
