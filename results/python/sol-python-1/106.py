from decimal import Decimal, DecimalException

from runtime import HttpError


def handle(args, request, response):
    if "celsius" not in args:
        raise HttpError(400, "celsius is required")

    value = args["celsius"]
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise HttpError(400, "celsius must be a finite decimal number")

    try:
        celsius = Decimal(str(value))
        if not celsius.is_finite():
            raise HttpError(400, "celsius must be a finite decimal number")
        fahrenheit = celsius * 9 / 5 + 32
    except DecimalException:
        raise HttpError(400, "celsius must be a valid decimal number within the supported range") from None

    return str(fahrenheit)
