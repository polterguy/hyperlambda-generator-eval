from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    numbers = args.get("numbers")
    if not isinstance(numbers, list):
        raise HttpError(400, "numbers must be a list")

    totals = []
    running_total = 0
    for value in numbers:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HttpError(400, "numbers must contain only numeric values")
        running_total += value
        totals.append(running_total)

    return totals
