from runtime import HttpError


def handle(args, request, response):
    values = []
    for name in ("x", "y"):
        if name not in args:
            raise HttpError(400, f"Missing mandatory argument: {name}")
        value = args[name]
        if isinstance(value, bool) or not isinstance(value, int):
            raise HttpError(400, f"Argument '{name}' must be an integer")
        values.append(value)

    return values[0] + values[1]
