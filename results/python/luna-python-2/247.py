from runtime import HttpError, path, virtual, db_path, log


def _parse_int(name, value):
    if isinstance(value, bool):
        raise HttpError(400, f"{name} must be an integer")
    try:
        parsed = int(value)
    except (TypeError, ValueError, OverflowError):
        raise HttpError(400, f"{name} must be an integer")
    if isinstance(value, float) and not value.is_integer():
        raise HttpError(400, f"{name} must be an integer")
    if isinstance(value, str) and str(parsed) != value.strip():
        raise HttpError(400, f"{name} must be an integer")
    return parsed


def handle(args, request, response):
    page = _parse_int("page", args["page"]) if "page" in args else 1
    size = _parse_int("size", args["size"]) if "size" in args else 25
    return {"page": page, "size": size}
