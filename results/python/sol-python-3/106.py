import math

from runtime import HttpError


def handle(args, request, response):
    value = args.get("celsius")
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise HttpError(400, "celsius is required and must be a finite decimal.")

    try:
        celsius = float(value)
    except (ValueError, OverflowError):
        raise HttpError(400, "celsius must be a finite decimal.") from None

    if not math.isfinite(celsius):
        raise HttpError(400, "celsius must be a finite decimal.")

    fahrenheit = celsius * 9 / 5 + 32
    if not math.isfinite(fahrenheit):
        fahrenheit = celsius / 5 * 9 + 32
    if not math.isfinite(fahrenheit):
        raise HttpError(400, "celsius is outside the supported range.")

    return fahrenheit
