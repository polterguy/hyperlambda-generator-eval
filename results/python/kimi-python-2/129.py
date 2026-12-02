from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    if "total" not in args:
        raise HttpError(400, "Missing mandatory argument: total")

    raw = args["total"]
    try:
        total = Decimal(str(raw))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Invalid argument: total must be a decimal number")

    if not total.is_finite():
        raise HttpError(400, "Invalid argument: total must be a finite decimal number")

    if total < Decimal("100"):
        return 0
    if total < Decimal("500"):
        return 5
    return 10
