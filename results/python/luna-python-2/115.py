from runtime import HttpError


def handle(args, request, response):
    number = args.get("number")
    width = args.get("width")

    if isinstance(number, bool) or not isinstance(number, int):
        raise HttpError(400, "number must be an integer")
    if isinstance(width, bool) or not isinstance(width, int):
        raise HttpError(400, "width must be an integer")

    return str(number).zfill(width)
