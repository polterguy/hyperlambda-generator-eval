from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "n" not in args:
        raise HttpError(400, "Missing mandatory argument: n")

    n = args["n"]
    if isinstance(n, bool):
        raise HttpError(400, "Argument 'n' must be an integer")
    if isinstance(n, float) and n.is_integer():
        n = int(n)
    if not isinstance(n, int):
        raise HttpError(400, "Argument 'n' must be an integer")
    if n < 1:
        raise HttpError(400, "Argument 'n' must be a positive integer")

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
