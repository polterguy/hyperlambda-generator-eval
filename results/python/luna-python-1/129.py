from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    if "total" not in args:
        raise HttpError(400, "Missing required argument: total")

    value = args["total"]
    if isinstance(value, bool) or value is None:
        raise HttpError(400, "total must be a decimal")

    try:
        total = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "total must be a decimal")

    if not total.is_finite():
        raise HttpError(400, "total must be a finite decimal")

    if total < 100:
        return 0
    if total < 500:
        return 5
    return 10
