from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    if "value" not in args:
        raise HttpError(400, "Missing required argument: value")

    value = args["value"]
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise HttpError(400, "value must be a finite decimal number")

    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "value must be a finite decimal number") from None

    if not number.is_finite():
        raise HttpError(400, "value must be a finite decimal number")

    return round(number)
