from runtime import HttpError


def handle(args, request, response):
    if "x" not in args or "y" not in args:
        raise HttpError(400, "Both x and y are required")

    x = args["x"]
    y = args["y"]
    if isinstance(x, bool) or not isinstance(x, int):
        raise HttpError(400, "x must be an integer")
    if isinstance(y, bool) or not isinstance(y, int):
        raise HttpError(400, "y must be an integer")

    return x + y
