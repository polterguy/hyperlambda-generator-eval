import math

from runtime import HttpError


def handle(args, request, response):
    if "celsius" not in args:
        raise HttpError(400, "Missing required argument: celsius")

    celsius = args["celsius"]
    if isinstance(celsius, bool) or not isinstance(celsius, (int, float)):
        raise HttpError(400, "celsius must be a decimal number")

    celsius = float(celsius)
    if not math.isfinite(celsius):
        raise HttpError(400, "celsius must be a finite number")

    return celsius * 9 / 5 + 32
