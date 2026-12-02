from urllib.parse import quote

from runtime import HttpError


def handle(args, request, response):
    if "text" not in args:
        raise HttpError(400, "Missing mandatory argument: text")

    text = args["text"]
    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string")

    return quote(text, safe="")
