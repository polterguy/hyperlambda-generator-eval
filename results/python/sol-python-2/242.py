from runtime import HttpError


def handle(args, request, response):
    color = args.get("color")
    if not isinstance(color, str) or color not in ("red", "green", "blue"):
        raise HttpError(400, "color is required and must be red, green, or blue.")
    return {"color": color}
