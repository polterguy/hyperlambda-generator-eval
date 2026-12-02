from decimal import Decimal, DecimalException

from runtime import HttpError


def _decimal_arg(args, name):
    value = args.get(name)
    if type(value) not in (str, int, float):
        raise HttpError(400, f"{name} is required and must be a decimal.")
    try:
        number = Decimal(str(value))
    except DecimalException:
        raise HttpError(400, f"{name} must be a valid decimal.") from None
    if not number.is_finite():
        raise HttpError(400, f"{name} must be a finite decimal.")
    return number


def handle(args, request, response):
    a = _decimal_arg(args, "a")
    b = _decimal_arg(args, "b")
    output = {}
    try:
        if b.is_zero():
            raise ZeroDivisionError("division by zero")
        quotient = a / b
        # Use a JSON number when it preserves the decimal value.
        number = float(quotient)
        output["result"] = number if Decimal(str(number)) == quotient else str(quotient)
    except (DecimalException, ZeroDivisionError) as error:
        output["error"] = str(error)
    finally:
        output["finished"] = True
    return output
