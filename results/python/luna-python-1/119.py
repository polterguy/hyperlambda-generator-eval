from runtime import HttpError


def handle(args, request, response):
    if "numbers" not in args:
        raise HttpError(400, "Missing required argument: numbers")

    numbers = args["numbers"]
    if not isinstance(numbers, list) or any(
        isinstance(value, bool) or not isinstance(value, (int, float))
        for value in numbers
    ):
        raise HttpError(400, "numbers must be a list of numeric values")

    return sum(numbers)
