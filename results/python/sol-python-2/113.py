from urllib.parse import quote

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "text is required and must be a string")

    try:
        return quote(text, safe="")
    except UnicodeEncodeError:
        raise HttpError(400, "text must contain valid Unicode characters") from None
