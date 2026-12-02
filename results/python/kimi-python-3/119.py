from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict) or "numbers" not in args:
        raise HttpError(400, "Missing mandatory argument: numbers")

    numbers = args["numbers"]

    if not isinstance(numbers, list):
        raise HttpError(400, "Argument 'numbers' must be a list of numeric values")

    for item in numbers:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise HttpError(400, "All elements of 'numbers' must be numeric values")

    return sum(numbers)
