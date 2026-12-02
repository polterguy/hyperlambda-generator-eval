from runtime import HttpError


def handle(args, request, response):
    for name in ("x", "y"):
        if name not in args:
            raise HttpError(400, f"Missing mandatory argument: {name}")
        value = args[name]
        if isinstance(value, bool) or not isinstance(value, int):
            raise HttpError(400, f"Argument {name} must be an integer")

    return args["x"] + args["y"]
