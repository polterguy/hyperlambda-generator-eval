from runtime import HttpError


def handle(args, request, response):
    value = args.get("value")
    if value is None:
        raise HttpError(400, "Missing mandatory argument: value")

    try:
        try:
            number = int(value)
        except (ValueError, TypeError):
            raise ValueError("Not a number")
    except ValueError as e:
        return {"error": "Wrapped: " + str(e)}

    return {"number": number}
