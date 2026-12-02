from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    if "total" not in args:
        raise HttpError(400, "total is required")

    value = args["total"]
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise HttpError(400, "total must be a finite decimal number")

    try:
        total = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "total must be a finite decimal number") from None

    if not total.is_finite():
        raise HttpError(400, "total must be a finite decimal number")

    if total < 100:
        return 0
    if total < 500:
        return 5
    return 10
