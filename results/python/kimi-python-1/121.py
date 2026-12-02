from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "numbers" not in args:
        raise HttpError(400, "Missing mandatory argument 'numbers'")

    numbers = args["numbers"]

    if not isinstance(numbers, list):
        raise HttpError(400, "Argument 'numbers' must be a list of numeric values")

    if len(numbers) == 0:
        raise HttpError(400, "Argument 'numbers' must contain at least one value")

    for item in numbers:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise HttpError(400, "Every element of 'numbers' must be a numeric value")

    ordered = sorted(numbers)
    count = len(ordered)
    middle = count // 2

    if count % 2 == 1:
        return ordered[middle]

    return (ordered[middle - 1] + ordered[middle]) / 2
