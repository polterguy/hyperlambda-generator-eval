import hashlib

from runtime import HttpError


def handle(args, request, response):
    if not isinstance(args, dict):
        raise HttpError(400, "Invalid arguments")

    if "text" not in args:
        raise HttpError(400, "Missing mandatory argument: text")

    text = args["text"]
    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string")

    return hashlib.sha512(text.encode("utf-8")).hexdigest()
