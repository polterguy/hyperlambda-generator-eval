import math
from decimal import Decimal, DecimalException, InvalidOperation

from runtime import HttpError


def _decimal_argument(args, name):
    if name not in args:
        raise HttpError(400, f"Missing required argument: {name}")

    value = args[name]
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise HttpError(400, f"{name} must be a finite decimal")

    try:
        number = Decimal(str(value))
    except InvalidOperation:
        raise HttpError(400, f"{name} must be a finite decimal") from None

    if not number.is_finite():
        raise HttpError(400, f"{name} must be a finite decimal")
    return number


def handle(args, request, response):
    a = _decimal_argument(args, "a")
    b = _decimal_argument(args, "b")
    result = {}

    try:
        if b.is_zero():
            raise ZeroDivisionError("division by zero")
        quotient = a / b
        number = float(quotient)
        # Use decimal text if conversion would overflow or erase a nonzero result.
        result["result"] = (
            number
            if math.isfinite(number) and (number != 0 or quotient.is_zero())
            else str(quotient)
        )
    except (DecimalException, ZeroDivisionError) as error:
        result["error"] = str(error)
    finally:
        result["finished"] = True

    return result
