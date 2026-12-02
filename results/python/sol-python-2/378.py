import math
from decimal import Decimal, DecimalException

from runtime import HttpError


def decimal_argument(args, name):
    if name not in args:
        raise HttpError(400, f"Missing argument: {name}")

    value = args[name]
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise HttpError(400, f"{name} must be a decimal")

    try:
        number = Decimal(str(value))
    except (DecimalException, ValueError):
        raise HttpError(400, f"{name} must be a decimal") from None

    if not number.is_finite():
        raise HttpError(400, f"{name} must be a finite decimal")
    return number


def handle(args, request, response):
    a = decimal_argument(args, "a")
    b = decimal_argument(args, "b")
    output = {}

    try:
        quotient = a / b
    except DecimalException as exc:
        output["error"] = str(exc)
    else:
        number = float(quotient)
        if math.isfinite(number) and (number != 0 or quotient == 0):
            output["result"] = number
        else:
            output["result"] = str(quotient)
    finally:
        output["finished"] = True

    return output
