from decimal import Decimal, DecimalException

from runtime import HttpError


def _decimal_argument(args, name):
    if name not in args:
        raise HttpError(400, f"Missing required argument: {name}")

    value = args[name]
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise HttpError(400, f"{name} must be a finite decimal")

    try:
        number = Decimal(str(value))
    except (DecimalException, ValueError):
        raise HttpError(400, f"{name} must be a finite decimal") from None

    if not number.is_finite():
        raise HttpError(400, f"{name} must be a finite decimal")
    return number


def handle(args, request, response):
    part = _decimal_argument(args, "part")
    total = _decimal_argument(args, "total")

    if total.is_zero():
        return 0

    try:
        return str(part * 100 / total)
    except DecimalException:
        raise HttpError(400, "Percentage is outside the supported decimal range") from None
