from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    def parse_decimal(name):
        if name not in args:
            raise HttpError(400, f"Missing required argument: {name}")
        value = args[name]
        if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
            raise HttpError(400, f"Invalid decimal argument: {name}")
        try:
            return Decimal(str(value))
        except (InvalidOperation, ValueError):
            raise HttpError(400, f"Invalid decimal argument: {name}")

    a = parse_decimal("a")
    b = parse_decimal("b")
    result = {}

    try:
        result["result"] = float(a / b)
    except Exception as error:
        result["error"] = str(error)
    finally:
        result["finished"] = True

    return result
