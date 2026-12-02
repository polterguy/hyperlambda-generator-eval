from numbers import Real
from runtime import HttpError


def handle(args, request, response):
    if "numbers" not in args:
        raise HttpError(400, "Missing required argument: numbers")

    numbers = args["numbers"]
    if not isinstance(numbers, list) or not numbers:
        raise HttpError(400, "numbers must be a non-empty list of numeric values")

    if any(isinstance(value, bool) or not isinstance(value, Real) for value in numbers):
        raise HttpError(400, "numbers must contain only numeric values")

    numbers = sorted(numbers)
    middle = len(numbers) // 2

    if len(numbers) % 2:
        return numbers[middle]
    return (numbers[middle - 1] + numbers[middle]) / 2
