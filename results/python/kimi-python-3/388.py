from runtime import HttpError


def _to_number(value):
    """Convert value to int, raising a new error with message 'Not a number' on failure."""
    try:
        return int(value)
    except ValueError:
        raise ValueError("Not a number")


def handle(args, request, response):
    if "value" not in args or not isinstance(args["value"], str):
        raise HttpError(400, "Missing or invalid mandatory argument: value")

    # Outer error handler
    try:
        number = _to_number(args["value"])
    except ValueError as exc:
        return {"error": "Wrapped: " + str(exc)}

    return {"number": number}
