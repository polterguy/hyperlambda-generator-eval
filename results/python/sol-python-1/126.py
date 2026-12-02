from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "text is required and must be a string")
    return text.casefold() == text[::-1].casefold()
