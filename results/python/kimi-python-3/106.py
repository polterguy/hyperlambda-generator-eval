from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "celsius" not in args:
        raise HttpError(400, "Missing mandatory argument: celsius")

    raw = args["celsius"]
    if isinstance(raw, bool) or not isinstance(raw, (int, float, str)):
        raise HttpError(400, "Argument 'celsius' must be a decimal number")

    try:
        celsius = Decimal(str(raw))
    except InvalidOperation:
        raise HttpError(400, "Argument 'celsius' must be a decimal number")

    if not celsius.is_finite():
        raise HttpError(400, "Argument 'celsius' must be a finite decimal number")

    fahrenheit = celsius * Decimal(9) / Decimal(5) + Decimal(32)

    return float(fahrenheit)
