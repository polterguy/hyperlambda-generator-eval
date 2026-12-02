import math

from runtime import HttpError


def handle(args, request, response):
    if "value" not in args:
        raise HttpError(400, "Missing mandatory argument: value")

    value = args["value"]

    if isinstance(value, bool):
        raise HttpError(400, "Invalid argument: value must be a decimal number")

    if isinstance(value, str):
        try:
            value = float(value)
        except ValueError:
            raise HttpError(400, "Invalid argument: value must be a decimal number")

    if not isinstance(value, (int, float)):
        raise HttpError(400, "Invalid argument: value must be a decimal number")

    if not math.isfinite(value):
        raise HttpError(400, "Invalid argument: value must be a finite number")

    return round(value)
