from runtime import HttpError, path, virtual, db_path, log


def _as_integer(value, name):
    if isinstance(value, bool):
        raise HttpError(400, f"Argument '{name}' must be an integer")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        text = value.strip()
        if text and text.lstrip("+-").isdigit():
            return int(text)
    raise HttpError(400, f"Argument '{name}' must be an integer")


def handle(args, request, response):
    for name in ("x", "y"):
        if name not in args or args[name] is None:
            raise HttpError(400, f"Missing mandatory argument '{name}'")

    x = _as_integer(args["x"], "x")
    y = _as_integer(args["y"], "y")

    return x + y
