from runtime import HttpError


def handle(args, request, response):
    if "numbers" not in args:
        raise HttpError(400, "Missing mandatory argument: numbers")

    numbers = args["numbers"]

    if not isinstance(numbers, (list, tuple)):
        raise HttpError(400, "numbers must be a list of numeric values")

    if len(numbers) < 2:
        raise HttpError(400, "numbers must contain at least two values")

    for value in numbers:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HttpError(400, "numbers must contain only numeric values")

    distinct = set(numbers)
    if len(distinct) < 2:
        raise HttpError(422, "numbers must contain at least two distinct values")

    return sorted(distinct, reverse=True)[1]
