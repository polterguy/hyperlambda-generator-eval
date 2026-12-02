from html import escape, unescape

from runtime import HttpError


def handle(args, request, response):
    if "text" not in args or not isinstance(args["text"], str):
        raise HttpError(400, '"text" must be a string')

    encoded = escape(args["text"])
    return {
        "encoded": encoded,
        "decoded": unescape(encoded),
    }
