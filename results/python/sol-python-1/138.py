from runtime import HttpError


def handle(args, request, response):
    page_size = args.get("page-size", 25)
    if type(page_size) is not int:
        raise HttpError(400, "page-size must be an integer")
    return page_size
