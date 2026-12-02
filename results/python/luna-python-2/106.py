from decimal import Decimal, InvalidOperation

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "celsius" not in args:
        raise HttpError(400, "Missing required argument: celsius")

    value = args["celsius"]
    if isinstance(value, bool):
        raise HttpError(400, "celsius must be a decimal number")

    try:
        celsius = Decimal(str(value))
        if not celsius.is_finite():
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        raise HttpError(400, "celsius must be a decimal number")

    return float(celsius * Decimal(9) / Decimal(5) + Decimal(32))
