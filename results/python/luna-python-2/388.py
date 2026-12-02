from runtime import HttpError


def handle(args, request, response):
    if "value" not in args:
        raise HttpError(400, "Missing required argument: value")

    value = args["value"]
    if not isinstance(value, str):
        raise HttpError(400, "Argument value must be a string")

    try:
        try:
            number = int(value)
        except (ValueError, TypeError):
            raise ValueError("Not a number")
        return {"number": number}
    except ValueError as error:
        return {"error": f"Wrapped: {error}"}
