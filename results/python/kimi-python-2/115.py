from runtime import HttpError


def _require_int(args, name):
    if name not in args:
        raise HttpError(400, f"missing mandatory argument: {name}")
    value = args[name]
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f"argument '{name}' must be an integer")
    return value


def handle(args, request, response):
    number = _require_int(args, "number")
    width = _require_int(args, "width")

    s = str(number)
    if len(s) >= width:
        return s
    return "0" * (width - len(s)) + s
