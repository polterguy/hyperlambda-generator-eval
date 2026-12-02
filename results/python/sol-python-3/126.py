from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "text is required and must be a string")

    folded = text.casefold()
    return folded == folded[::-1]
