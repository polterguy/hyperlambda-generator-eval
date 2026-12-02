from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "page-size" not in args:
        return 25

    value = args["page-size"]
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, "page-size must be an integer")

    return value
