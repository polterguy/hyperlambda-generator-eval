from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list):
        raise HttpError(400, "numbers must be a list")

    if not numbers:
        raise HttpError(400, "numbers must not be empty")

    if any(isinstance(value, bool) or not isinstance(value, (int, float)) for value in numbers):
        raise HttpError(400, "numbers must contain only numeric values")

    return max(numbers)
