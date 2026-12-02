import math
from decimal import Decimal, InvalidOperation

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict) or "value" not in args:
        raise HttpError(400, "Missing mandatory argument: value")

    raw = args["value"]

    # Reject booleans explicitly (bool is a subclass of int in Python).
    if isinstance(raw, bool) or raw is None:
        raise HttpError(400, "Argument 'value' must be a decimal number")

    try:
        number = Decimal(str(raw))
    except (InvalidOperation, ValueError):
        raise HttpError(400, "Argument 'value' must be a decimal number")

    if not number.is_finite():
        raise HttpError(400, "Argument 'value' must be a finite decimal number")

    return {
        "floor": math.floor(number),
        "ceil": math.ceil(number),
    }
