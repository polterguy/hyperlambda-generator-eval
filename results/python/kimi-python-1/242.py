from runtime import HttpError

ALLOWED_COLORS = ("red", "green", "blue")


def handle(args, request, response):
    color = args.get("color")
    if color is None:
        raise HttpError(400, "Missing mandatory argument: color")
    if not isinstance(color, str) or color not in ALLOWED_COLORS:
        raise HttpError(400, 'Invalid color: must be one of "red", "green" or "blue"')
    return {color: color}
