from runtime import HttpError


def handle(args, request, response):
    title = args.get("title")
    if title is None:
        raise HttpError(400, "Missing mandatory argument: title")
    if not isinstance(title, str):
        raise HttpError(400, "Argument 'title' must be a string")

    response.status = 201
    return {"title": title, "created": True}
