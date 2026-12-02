from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "numbers" not in args:
        raise HttpError(400, "Missing mandatory argument: numbers")

    numbers = args["numbers"]

    if not isinstance(numbers, list):
        raise HttpError(400, "Argument 'numbers' must be a list")

    if len(numbers) < 2:
        raise HttpError(400, "Argument 'numbers' must contain at least two values")

    for value in numbers:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HttpError(400, "Argument 'numbers' must contain only numeric values")

    distinct = sorted(set(numbers), reverse=True)

    if len(distinct) < 2:
        raise HttpError(400, "Argument 'numbers' must contain at least two distinct values")

    return distinct[1]
