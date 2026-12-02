import math

from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if numbers is None:
        raise HttpError(400, "Missing mandatory argument: numbers")
    if not isinstance(numbers, list) or len(numbers) < 2:
        raise HttpError(400, "numbers must be a list of at least two numeric values")
    for n in numbers:
        if isinstance(n, bool) or not isinstance(n, (int, float)):
            raise HttpError(400, "numbers must contain only numeric values")
        if isinstance(n, float) and math.isnan(n):
            raise HttpError(400, "numbers must not contain NaN")

    distinct = sorted(set(numbers), reverse=True)
    if len(distinct) < 2:
        raise HttpError(400, "numbers must contain at least two distinct values")

    return distinct[1]
