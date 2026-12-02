import math

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "n" not in args:
        raise HttpError(400, "Missing mandatory argument: n")

    n = args["n"]
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise HttpError(400, "Argument n must be a non-negative integer")

    return math.factorial(n)
