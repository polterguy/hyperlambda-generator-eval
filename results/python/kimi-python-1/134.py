import math
from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    if "value" not in args:
        raise HttpError(400, "Missing mandatory argument: value")

    raw = args["value"]
    try:
        value = Decimal(str(raw))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Invalid argument: value must be a decimal number")

    if not value.is_finite():
        raise HttpError(400, "Invalid argument: value must be a finite decimal number")

    return {
        "floor": math.floor(value),
        "ceil": math.ceil(value),
    }
