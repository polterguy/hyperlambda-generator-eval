from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    values = []
    for name in ("x", "y"):
        value = args.get(name)
        if isinstance(value, bool) or not isinstance(value, int):
            raise HttpError(400, f"{name} must be an integer")
        values.append(value)
    return values[0] + values[1]
