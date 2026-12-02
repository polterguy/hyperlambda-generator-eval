from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    if "celsius" not in args:
        raise HttpError(400, "Missing required argument: celsius")

    value = args["celsius"]
    if isinstance(value, bool):
        raise HttpError(400, "celsius must be a decimal number")

    try:
        celsius = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "celsius must be a decimal number")

    if not celsius.is_finite():
        raise HttpError(400, "celsius must be a finite decimal number")

    return float(celsius * 9 / 5 + 32)
