from math import isfinite
from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list) or len(numbers) < 2:
        raise HttpError(400, "numbers must be a list of at least two numeric values")

    if any(
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or (isinstance(value, float) and not isfinite(value))
        for value in numbers
    ):
        raise HttpError(400, "numbers must contain only finite numeric values")

    distinct = sorted(set(numbers), reverse=True)
    if len(distinct) < 2:
        raise HttpError(400, "numbers must contain at least two distinct values")

    return distinct[1]
