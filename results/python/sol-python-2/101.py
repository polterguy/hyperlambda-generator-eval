from runtime import HttpError


def handle(args, request, response):
    for name in ("x", "y"):
        if type(args.get(name)) is not int:
            raise HttpError(400, f"{name} is required and must be an integer.")

    return args["x"] + args["y"]
