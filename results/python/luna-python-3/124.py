from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    n = args.get("n")
    if isinstance(n, bool) or not isinstance(n, int):
        raise HttpError(400, "n must be an integer")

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
