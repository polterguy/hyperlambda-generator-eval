from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list) or any(
        isinstance(value, bool) or not isinstance(value, (int, float))
        for value in numbers
    ):
        raise HttpError(400, "numbers must be a list of numeric values")

    total = 0
    result = []
    for value in numbers:
        total += value
        result.append(total)
    return result
