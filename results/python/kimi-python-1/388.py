from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "value" not in args:
        raise HttpError(400, "Missing mandatory argument: value")

    value = args["value"]

    try:
        try:
            number = int(value)
        except (ValueError, TypeError):
            raise ValueError("Not a number")
    except ValueError as error:
        return {"error": "Wrapped: " + str(error)}

    return {"number": number}
