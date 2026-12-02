from runtime import HttpError


def handle(args, request, response):
    color = args.get("color")
    if not isinstance(color, str) or color not in ("red", "green", "blue"):
        raise HttpError(400, "color must be one of: red, green, blue")
    return {"color": color}
