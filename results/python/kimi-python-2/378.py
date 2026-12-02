from decimal import Decimal, InvalidOperation

from runtime import HttpError


def _decimal_argument(name, value):
    if isinstance(value, bool):
        raise HttpError(400, f'Argument "{name}" must be a decimal number')
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, f'Argument "{name}" must be a decimal number')
    if not number.is_finite():
        raise HttpError(400, f'Argument "{name}" must be a finite decimal number')
    return number


def handle(args, request, response):
    missing = [name for name in ("a", "b") if name not in args]
    if missing:
        raise HttpError(400, "Missing mandatory argument(s): " + ", ".join(missing))

    a = _decimal_argument("a", args["a"])
    b = _decimal_argument("b", args["b"])

    body = {}
    try:
        body["result"] = float(a / b)
    except Exception as exc:
        body["error"] = str(exc)
    finally:
        body["finished"] = True

    return body
