from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from runtime import HttpError


def handle(args, request, response):
    if "value" not in args:
        raise HttpError(400, "Missing required argument: value")

    value = args["value"]
    if isinstance(value, bool):
        raise HttpError(400, "value must be a decimal number")

    try:
        number = Decimal(str(value))
        if not number.is_finite():
            raise ValueError
        return int(number.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
    except (InvalidOperation, ValueError, TypeError):
        raise HttpError(400, "value must be a decimal number")
