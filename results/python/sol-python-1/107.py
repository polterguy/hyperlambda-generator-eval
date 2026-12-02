from decimal import Decimal, DecimalException, localcontext

from runtime import HttpError


def _decimal_arg(args, name):
    if name not in args:
        raise HttpError(400, f"Missing required argument: {name}")

    value = args[name]
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise HttpError(400, f"{name} must be a finite decimal")

    try:
        number = Decimal(str(value))
    except DecimalException:
        raise HttpError(400, f"{name} must be a finite decimal") from None

    if not number.is_finite():
        raise HttpError(400, f"{name} must be a finite decimal")
    return number


def handle(args, request, response):
    part = _decimal_arg(args, "part")
    total = _decimal_arg(args, "total")

    if total.is_zero():
        return 0

    try:
        with localcontext() as ctx:
            ctx.prec = max(28, len(part.as_tuple().digits) + 2,
                           len(total.as_tuple().digits))
            return str(part * 100 / total)
    except DecimalException:
        raise HttpError(400, "Percentage is outside the supported decimal range") from None
