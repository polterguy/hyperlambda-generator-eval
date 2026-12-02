import re

from runtime import HttpError

_NON_ALNUM = re.compile(r"[^A-Za-z0-9]")


def handle(args, request, response):
    if not isinstance(args, dict) or "text" not in args:
        raise HttpError(400, "Missing mandatory argument: text")
    text = args["text"]
    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string")
    return _NON_ALNUM.sub("", text)
