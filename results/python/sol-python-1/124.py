from runtime import HttpError


def handle(args, request, response):
    n = args.get("n")
    if type(n) is not int or n < 0:
        raise HttpError(400, "n must be a non-negative integer")

    return [
        (("Fizz" if i % 3 == 0 else "") + ("Buzz" if i % 5 == 0 else ""))
        or str(i)
        for i in range(1, n + 1)
    ]
