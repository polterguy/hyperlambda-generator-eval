from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from runtime import HttpError


def handle(args, request, response):
    if "value" not in args or args["value"] is None:
        raise HttpError(400, "Missing mandatory argument: value")

    raw = args["value"]
    if isinstance(raw, bool):
        raise HttpError(400, "Argument 'value' must be a decimal number")

    try:
        number = Decimal(str(raw))
    except (InvalidOperation, TypeError, ValueError):
        raise HttpError(400, "Argument 'value' must be a decimal number")

    if not number.is_finite():
        raise HttpError(400, "Argument 'value' must be a finite decimal number")

    rounded = number.quantize(Decimal("1"), rounding=ROUND_HALF_UP)
    return int(rounded)
