import math

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict) or "n" not in args:
        raise HttpError(400, "missing mandatory argument: n")

    n = args["n"]

    # Accept a real integer (booleans are not valid) or a digit string.
    if isinstance(n, bool):
        raise HttpError(400, "argument n must be a non-negative integer")
    if isinstance(n, str):
        if not n.isdigit():
            raise HttpError(400, "argument n must be a non-negative integer")
        n = int(n)
    if not isinstance(n, int):
        raise HttpError(400, "argument n must be a non-negative integer")
    if n < 0:
        raise HttpError(400, "argument n must be a non-negative integer")

    return math.factorial(n)
