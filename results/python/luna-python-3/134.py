from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_FLOOR

from runtime import HttpError


def handle(args, request, response):
    if "value" not in args or args["value"] is None or isinstance(args["value"], bool):
        raise HttpError(400, "value must be a decimal number")

    try:
        value = Decimal(str(args["value"]))
        if not value.is_finite():
            raise ValueError
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "value must be a finite decimal number")

    return {
        "floor": int(value.to_integral_value(rounding=ROUND_FLOOR)),
        "ceil": int(value.to_integral_value(rounding=ROUND_CEILING)),
    }
