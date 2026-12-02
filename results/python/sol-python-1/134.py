from decimal import Decimal, InvalidOperation
from math import ceil, floor

from runtime import HttpError


def handle(args, request, response):
    if "value" not in args:
        raise HttpError(400, "Missing required argument: value")

    raw = args["value"]
    if type(raw) not in (int, float, str):
        raise HttpError(400, "value must be a finite decimal number")

    try:
        value = Decimal(str(raw)) if isinstance(raw, float) else Decimal(raw)
    except InvalidOperation:
        raise HttpError(400, "value must be a finite decimal number") from None

    if not value.is_finite():
        raise HttpError(400, "value must be a finite decimal number")

    return {"floor": floor(value), "ceil": ceil(value)}
