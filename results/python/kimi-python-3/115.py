from runtime import HttpError, path, virtual, db_path, log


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
    return str(number).zfill(width)
