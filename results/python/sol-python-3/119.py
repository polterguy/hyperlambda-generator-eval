from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list) or any(
        type(value) not in (int, float) for value in numbers
    ):
        raise HttpError(400, "numbers must be a list of numeric values")
    return sum(numbers)
