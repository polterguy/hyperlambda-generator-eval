from runtime import HttpError


def _parse_int(name, value, default):
    if value is None:
        return default
    if isinstance(value, bool):
        raise HttpError(400, f"Argument '{name}' must be an integer")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if value.is_integer():
            return int(value)
        raise HttpError(400, f"Argument '{name}' must be an integer")
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            raise HttpError(400, f"Argument '{name}' must be an integer")
    raise HttpError(400, f"Argument '{name}' must be an integer")


def handle(args, request, response):
    page = _parse_int("page", args.get("page"), 1)
    size = _parse_int("size", args.get("size"), 25)
    return {"page": page, "size": size}
