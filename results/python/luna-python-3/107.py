from decimal import Decimal, DecimalException

from runtime import HttpError


def handle(args, request, response):
    values = {}
    for name in ("part", "total"):
        if name not in args:
            raise HttpError(400, f"Missing required argument: {name}")
        value = args[name]
        if isinstance(value, bool):
            raise HttpError(400, f"Invalid decimal argument: {name}")
        try:
            number = Decimal(str(value))
        except (DecimalException, ValueError, TypeError):
            raise HttpError(400, f"Invalid decimal argument: {name}")
        if not number.is_finite():
            raise HttpError(400, f"Invalid decimal argument: {name}")
        values[name] = number

    if values["total"] == 0:
        return 0

    try:
        result = float(values["part"] * 100 / values["total"])
    except (DecimalException, OverflowError):
        raise HttpError(400, "Percentage is out of range")

    if not __import__("math").isfinite(result):
        raise HttpError(400, "Percentage is out of range")
    return result
