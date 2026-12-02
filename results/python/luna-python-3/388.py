from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "value" not in args or not isinstance(args["value"], str):
        raise HttpError(400, "value must be a string")

    try:
        number = int(args["value"])
    except (ValueError, OverflowError):
        return {"error": "Wrapped: Not a number"}

    return {"number": number}
