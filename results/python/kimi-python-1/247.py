from runtime import HttpError


def _parse_int(value, name):
    if value is None:
        return None
    if isinstance(value, bool):
        raise HttpError(400, "argument '%s' must be an integer" % name)
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            raise HttpError(400, "argument '%s' must be an integer" % name)
    raise HttpError(400, "argument '%s' must be an integer" % name)


def handle(args, request, response):
    page = _parse_int(args.get("page"), "page")
    size = _parse_int(args.get("size"), "size")

    if page is None:
        page = 1
    if size is None:
        size = 25

    return {"page": page, "size": size}
