from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    value = args.get("page-size", 25)
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, "page-size must be an integer")
    return value
