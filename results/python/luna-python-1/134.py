from decimal import Decimal, InvalidOperation, ROUND_FLOOR, ROUND_CEILING

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "value" not in args:
        raise HttpError(400, "Missing required argument: value")

    value = args["value"]
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise HttpError(400, "Argument 'value' must be a decimal number")

    try:
        number = Decimal(str(value))
        if not number.is_finite():
            raise ValueError
        floor_value = int(number.to_integral_value(rounding=ROUND_FLOOR))
        ceil_value = int(number.to_integral_value(rounding=ROUND_CEILING))
    except (InvalidOperation, ValueError, OverflowError):
        raise HttpError(400, "Argument 'value' must be a finite decimal number")

    return {"floor": floor_value, "ceil": ceil_value}
