from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    values = {}
    for name in ("part", "total"):
        if name not in args:
            raise HttpError(400, f"Missing required argument: {name}")
        try:
            value = Decimal(str(args[name]))
        except (InvalidOperation, ValueError, TypeError):
            raise HttpError(400, f"Invalid decimal argument: {name}")
        if not value.is_finite():
            raise HttpError(400, f"Invalid decimal argument: {name}")
        values[name] = value

    part, total = values["part"], values["total"]
    if total == 0:
        return 0

    result = part * 100 / total
    if result == result.to_integral_value():
        return int(result)
    return float(result)
