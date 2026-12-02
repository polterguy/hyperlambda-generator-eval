from runtime import HttpError


def handle(args, request, response):
    value = args.get("value")
    if not isinstance(value, str):
        raise HttpError(400, "value is required and must be a string")

    try:
        try:
            number = int(value)
        except ValueError:
            raise ValueError("Not a number") from None
    except ValueError as error:
        response.status = 400
        return {"error": f"Wrapped: {error}"}

    return {"number": number}
