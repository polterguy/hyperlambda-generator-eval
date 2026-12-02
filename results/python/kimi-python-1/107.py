from decimal import Decimal, InvalidOperation

from runtime import HttpError


def _decimal_arg(name, args):
    if name not in args or args[name] is None:
        raise HttpError(400, f"Missing mandatory argument: {name}")
    value = args[name]
    if isinstance(value, bool):
        raise HttpError(400, f"Argument '{name}' must be a decimal number")
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, f"Argument '{name}' must be a valid decimal number")


def handle(args, request, response):
    part = _decimal_arg("part", args)
    total = _decimal_arg("total", args)

    if total == 0:
        return 0

    result = (part * 100) / total

    if result == result.to_integral_value():
        return int(result)
    return float(result)
