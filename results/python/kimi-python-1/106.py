from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "celsius" not in args:
        raise HttpError(400, "Missing mandatory argument: celsius")

    celsius = args["celsius"]

    if isinstance(celsius, bool):
        raise HttpError(400, "Invalid argument: celsius must be a decimal number")

    try:
        celsius_value = float(celsius)
    except (TypeError, ValueError):
        raise HttpError(400, "Invalid argument: celsius must be a decimal number")

    fahrenheit = celsius_value * 9 / 5 + 32

    return fahrenheit
