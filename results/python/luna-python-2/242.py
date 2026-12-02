from runtime import HttpError


def handle(args, request, response):
    color = args.get("color")
    if color not in ("red", "green", "blue"):
        raise HttpError(400, "color must be one of red, green or blue")
    return {color: color}
