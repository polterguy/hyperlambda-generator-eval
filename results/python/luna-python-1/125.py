from runtime import HttpError


def handle(args, request, response):
    n = args.get("n")
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise HttpError(400, "n must be a non-negative integer")

    result = 1
    for value in range(2, n + 1):
        result *= value
    return result
