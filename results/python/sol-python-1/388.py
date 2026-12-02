from runtime import HttpError


class ConversionError(Exception):
    pass


def handle(args, request, response):
    if "value" not in args or not isinstance(args["value"], str):
        raise HttpError(400, "value must be a string")

    try:
        try:
            number = int(args["value"])
        except ValueError:
            raise ConversionError("Not a number") from None
    except ConversionError as error:
        return {"error": f"Wrapped: {error}"}

    return {"number": number}
