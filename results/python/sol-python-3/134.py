import math
from decimal import Decimal, InvalidOperation

from runtime import HttpError


def handle(args, request, response):
    value = args.get("value")
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise HttpError(400, "value must be a finite decimal number")

    try:
        number = Decimal(str(value)) if isinstance(value, float) else Decimal(value)
    except InvalidOperation:
        raise HttpError(400, "value must be a finite decimal number") from None

    if not number.is_finite():
        raise HttpError(400, "value must be a finite decimal number")

    return {"floor": math.floor(number), "ceil": math.ceil(number)}
