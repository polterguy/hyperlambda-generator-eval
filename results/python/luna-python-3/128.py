from runtime import HttpError


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list):
        raise HttpError(400, "numbers must be a list")

    if any(isinstance(value, bool) or not isinstance(value, (int, float)) for value in numbers):
        raise HttpError(400, "numbers must contain only numeric values")

    totals = []
    running_total = 0
    for value in numbers:
        running_total += value
        totals.append(running_total)

    return totals
