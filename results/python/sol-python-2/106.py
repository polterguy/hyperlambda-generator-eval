from decimal import Decimal, DecimalException, localcontext

from runtime import HttpError


def handle(args, request, response):
    if "celsius" not in args:
        raise HttpError(400, "celsius is required.")

    value = args["celsius"]
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise HttpError(400, "celsius must be a finite decimal number.")

    try:
        celsius = Decimal(str(value))
        if not celsius.is_finite():
            raise HttpError(400, "celsius must be a finite decimal number.")

        with localcontext() as context:
            context.prec = max(28, len(celsius.as_tuple().digits) + 3)
            fahrenheit = celsius * 9 / 5 + 32
    except (DecimalException, ValueError):
        raise HttpError(400, "celsius must be a finite decimal number within the supported range.")

    return str(fahrenheit)
