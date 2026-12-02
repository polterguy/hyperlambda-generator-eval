import hashlib

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "'text' is required and must be a string.")

    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "'text' must be valid Unicode.") from None

    return hashlib.sha256(data).hexdigest()
