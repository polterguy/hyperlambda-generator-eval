from runtime import HttpError


def handle(args, request, response):
    title = args.get("title")
    if not isinstance(title, str):
        raise HttpError(400, "title must be a string")

    response.status = 201
    return {"title": title, "created": True}
