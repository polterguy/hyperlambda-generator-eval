from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "text must be a string")
    return "".join(ch for ch in text if ch.isascii() and ch.isalnum())
