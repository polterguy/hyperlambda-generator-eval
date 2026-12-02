from runtime import HttpError


def _to_int(value, name):
    if isinstance(value, bool):
        raise HttpError(400, f'Argument "{name}" must be an int')
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            raise HttpError(400, f'Argument "{name}" must be an int')
    raise HttpError(400, f'Argument "{name}" must be an int')


def handle(args, request, response):
    page = _to_int(args["page"], "page") if "page" in args else 1
    size = _to_int(args["size"], "size") if "size" in args else 25
    return {"page": page, "size": size}
