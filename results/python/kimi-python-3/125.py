import math

from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "n" not in args:
        raise HttpError(400, "Missing mandatory argument: n")

    n = args["n"]

    if isinstance(n, bool) or not isinstance(n, int):
        raise HttpError(400, "Argument n must be a non-negative integer")
    if n < 0:
        raise HttpError(400, "Argument n must be a non-negative integer")

    return math.factorial(n)
