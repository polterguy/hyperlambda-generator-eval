from runtime import HttpError


def handle(args, request, response):
    n = args.get("n")
    if n is None:
        raise HttpError(400, "missing mandatory argument: n")
    if isinstance(n, bool) or not isinstance(n, int):
        raise HttpError(400, "argument n must be an integer")
    if n < 1:
        raise HttpError(400, "argument n must be a positive integer")

    result = []
    for i in range(1, n + 1):
        if i % 3 == 0 and i % 5 == 0:
            result.append("FizzBuzz")
        elif i % 3 == 0:
            result.append("Fizz")
        elif i % 5 == 0:
            result.append("Buzz")
        else:
            result.append(str(i))
    return result
