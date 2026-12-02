from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "text must be a string")

    normalized = text.casefold()
    return normalized == normalized[::-1]
