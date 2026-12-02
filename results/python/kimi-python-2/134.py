import math

from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict) or "value" not in args:
        raise HttpError(400, "Missing mandatory argument 'value'.")

    raw = args["value"]

    # Booleans are a subclass of int; reject them explicitly.
    if isinstance(raw, bool):
        raise HttpError(400, "Argument 'value' must be a decimal number.")

    if isinstance(raw, (int, float)):
        number = float(raw)
    elif isinstance(raw, str):
        try:
            number = float(raw.strip())
        except ValueError:
            raise HttpError(400, "Argument 'value' must be a decimal number.")
    else:
        raise HttpError(400, "Argument 'value' must be a decimal number.")

    if not math.isfinite(number):
        raise HttpError(400, "Argument 'value' must be a finite decimal number.")

    return {
        "floor": math.floor(number),
        "ceil": math.ceil(number),
    }
