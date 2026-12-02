import hashlib

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if text is None:
        raise HttpError(400, "Missing mandatory argument: text")
    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
