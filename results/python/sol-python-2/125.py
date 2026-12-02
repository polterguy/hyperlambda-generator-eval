from math import factorial

from runtime import HttpError


def handle(args, request, response):
    n = args.get("n")
    if type(n) is not int or n < 0:
        raise HttpError(400, "n is required and must be a non-negative integer.")
    return factorial(n)
