from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR

from runtime import HttpError


def handle(args, request, response):
    if "value" not in args:
        raise HttpError(400, "Missing required argument: value")

    value = args["value"]
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise HttpError(400, "value must be a decimal number")

    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "value must be a decimal number")

    if not number.is_finite():
        raise HttpError(400, "value must be a finite decimal number")

    return {
        "floor": int(number.to_integral_value(rounding=ROUND_FLOOR)),
        "ceil": int(number.to_integral_value(rounding=ROUND_CEILING)),
    }
