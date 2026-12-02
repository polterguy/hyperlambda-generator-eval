from runtime import HttpError


class ConversionError(ValueError):
    pass


def _to_integer(value: str) -> int:
    try:
        return int(value)
    except ValueError as exc:
        raise ConversionError("Not a number") from exc


def handle(args, request, response):
    if "value" not in args:
        raise HttpError(400, "Missing required argument: value")

    value = args["value"]
    if not isinstance(value, str):
        raise HttpError(400, "value must be a string")

    try:
        return {"number": _to_integer(value)}
    except ConversionError as exc:
        return {"error": f"Wrapped: {exc}"}
