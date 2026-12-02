from runtime import HttpError


def handle(args, request, response):
    n = args.get("n")
    if type(n) is not int or n < 0:
        raise HttpError(400, "n must be a non-negative integer")
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result
