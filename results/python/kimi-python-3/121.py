from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if numbers is None:
        raise HttpError(400, "Missing mandatory argument: numbers")
    if not isinstance(numbers, list):
        raise HttpError(400, "Argument 'numbers' must be a list of numeric values")
    if len(numbers) == 0:
        raise HttpError(400, "Argument 'numbers' must contain at least one value")
    for value in numbers:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HttpError(400, "All elements of 'numbers' must be numeric values")

    ordered = sorted(numbers)
    count = len(ordered)
    middle = count // 2
    if count % 2 == 1:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2
