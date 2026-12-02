from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list) or not numbers:
        raise HttpError(400, "numbers must be a non-empty list of numeric values")
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) for value in numbers):
        raise HttpError(400, "numbers must contain only numeric values")
    return max(numbers)
