from runtime import HttpError, path, virtual, db_path, log

DEFAULT_PAGE_SIZE = 25


def handle(args, request, response):
    page_size = args.get("page-size", DEFAULT_PAGE_SIZE)

    if isinstance(page_size, bool) or not isinstance(page_size, int):
        raise HttpError(400, "page-size must be an integer")

    return page_size
