from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list) or not numbers:
        raise HttpError(400, "numbers must be a non-empty list of numeric values")

    for value in numbers:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HttpError(400, "numbers must be a non-empty list of numeric values")

    numbers = sorted(numbers)
    middle = len(numbers) // 2

    if len(numbers) % 2:
        return numbers[middle]

    return (numbers[middle - 1] + numbers[middle]) / 2
