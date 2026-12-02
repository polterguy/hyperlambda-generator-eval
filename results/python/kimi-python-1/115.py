from runtime import HttpError, path, virtual, db_path, log


def _mandatory_int(args, name):
    value = args.get(name)
    if value is None:
        raise HttpError(400, f"missing mandatory argument: {name}")
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f"argument {name} must be an integer")
    return value


def handle(args, request, response):
    number = _mandatory_int(args, "number")
    width = _mandatory_int(args, "width")
    return str(number).zfill(width)
