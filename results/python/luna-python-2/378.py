from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    values = {}
    for name in ("a", "b"):
        if name not in args:
            raise HttpError(400, f"Missing required argument: {name}")
        try:
            value = Decimal(str(args[name]))
        except (InvalidOperation, ValueError, TypeError):
            raise HttpError(400, f"Invalid decimal argument: {name}")
        if not value.is_finite():
            raise HttpError(400, f"Invalid decimal argument: {name}")
        values[name] = value

    result = {}
    try:
        try:
            result["result"] = float(values["a"] / values["b"])
        except Exception as exc:
            result["error"] = str(exc)
    finally:
        result["finished"] = True

    return result
