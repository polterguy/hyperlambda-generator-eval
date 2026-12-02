from runtime import HttpError


def handle(args, request, response):
    page_size = args.get("page-size", 25)

    if isinstance(page_size, bool):
        raise HttpError(400, "page-size must be an integer")

    if isinstance(page_size, str):
        try:
            page_size = int(page_size.strip())
        except ValueError:
            raise HttpError(400, "page-size must be an integer")

    if not isinstance(page_size, int):
        raise HttpError(400, "page-size must be an integer")

    return page_size
