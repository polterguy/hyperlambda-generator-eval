from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list) or not numbers:
        raise HttpError(400, "numbers must be a non-empty list of numeric values")
    if any(type(value) not in (int, float) for value in numbers):
        raise HttpError(400, "numbers must contain only numeric values")
    return max(numbers)
