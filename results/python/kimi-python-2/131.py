from runtime import HttpError


def handle(args, request, response):
    missing = [name for name in ("a", "b") if name not in args]
    if missing:
        raise HttpError(400, "Missing mandatory argument(s): " + ", ".join(missing))

    a = args["a"]
    b = args["b"]
    for name, value in (("a", a), ("b", b)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise HttpError(400, f"Argument '{name}' must be an integer")

    x, y = abs(a), abs(b)
    while y != 0:
        x, y = y, x % y
    return x
