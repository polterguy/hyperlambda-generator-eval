from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "n" not in args:
        raise HttpError(400, "Missing mandatory argument: n")

    n = args["n"]
    if isinstance(n, bool) or not isinstance(n, int):
        raise HttpError(400, "Argument 'n' must be an integer")

    result = []
    for i in range(1, n + 1):
        if i % 15 == 0:
            result.append("FizzBuzz")
        elif i % 3 == 0:
            result.append("Fizz")
        elif i % 5 == 0:
            result.append("Buzz")
        else:
            result.append(str(i))
    return result
