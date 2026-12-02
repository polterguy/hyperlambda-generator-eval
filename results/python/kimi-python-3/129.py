from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "total" not in args:
        raise HttpError(400, "Missing mandatory argument: total")

    raw = args["total"]
    if isinstance(raw, bool) or raw is None:
        raise HttpError(400, "Invalid argument: total must be a decimal number")

    try:
        total = Decimal(str(raw))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Invalid argument: total must be a decimal number")

    if not total.is_finite():
        raise HttpError(400, "Invalid argument: total must be a finite decimal number")

    if total < 100:
        return 0
    if total < 500:
        return 5
    return 10
