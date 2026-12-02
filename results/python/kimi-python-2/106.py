import math

from runtime import HttpError


def handle(args, request, response):
    if "celsius" not in args:
        raise HttpError(400, "Missing mandatory argument: celsius")

    value = args["celsius"]

    # Booleans are a subclass of int in Python; reject them explicitly.
    if isinstance(value, bool):
        raise HttpError(400, "Invalid argument: celsius must be a decimal number")

    try:
        celsius = float(value)
    except (TypeError, ValueError):
        raise HttpError(400, "Invalid argument: celsius must be a decimal number")

    if not math.isfinite(celsius):
        raise HttpError(400, "Invalid argument: celsius must be a finite decimal number")

    fahrenheit = celsius * 9 / 5 + 32
    return fahrenheit
