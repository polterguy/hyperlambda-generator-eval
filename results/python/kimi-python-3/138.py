from runtime import HttpError, path, virtual, db_path, log

DEFAULT_PAGE_SIZE = 25


def handle(args, request, response):
    value = args.get("page-size")

    if value is None:
        return DEFAULT_PAGE_SIZE

    if isinstance(value, bool):
        raise HttpError(400, "page-size must be an integer")

    if isinstance(value, int):
        return value

    if isinstance(value, str):
        try:
            return int(value.strip())
        except ValueError:
            raise HttpError(400, "page-size must be an integer")

    raise HttpError(400, "page-size must be an integer")
