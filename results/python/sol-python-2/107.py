from decimal import Decimal, DecimalException
from math import isfinite

from runtime import HttpError


def read_decimal(args, name):
    if name not in args:
        raise HttpError(400, f"Missing required argument: {name}")

    raw = args[name]
    if isinstance(raw, bool) or not isinstance(raw, (str, int, float)):
        raise HttpError(400, f"{name} must be a finite decimal")

    try:
        value = Decimal(str(raw))
    except (DecimalException, ValueError):
        raise HttpError(400, f"{name} must be a finite decimal") from None

    if not value.is_finite():
        raise HttpError(400, f"{name} must be a finite decimal")
    return value


def handle(args, request, response):
    part = read_decimal(args, "part")
    total = read_decimal(args, "total")

    if total.is_zero():
        return 0

    try:
        percentage = part * 100 / total
    except DecimalException:
        raise HttpError(400, "Percentage is outside the supported decimal range") from None

    number = float(percentage)
    if not isfinite(number) or (number == 0 and not percentage.is_zero()):
        return str(percentage)
    return number
