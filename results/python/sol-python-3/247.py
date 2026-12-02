from runtime import HttpError


def handle(args, request, response):
    page = args.get("page", 1)
    size = args.get("size", 25)

    if type(page) is not int:
        raise HttpError(400, "page must be an integer")
    if type(size) is not int:
        raise HttpError(400, "size must be an integer")

    return {"page": page, "size": size}
