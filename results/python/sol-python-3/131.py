from runtime import HttpError


def handle(args, request, response):
    for name in ("a", "b"):
        if type(args.get(name)) is not int:
            raise HttpError(400, f"Argument '{name}' must be an integer.")

    a, b = abs(args["a"]), abs(args["b"])
    while b:
        a, b = b, a % b
    return a
