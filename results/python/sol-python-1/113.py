from urllib.parse import quote

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "The 'text' argument is required and must be a string.")

    try:
        return quote(text, safe="")
    except UnicodeEncodeError:
        raise HttpError(400, "The 'text' argument must contain valid Unicode.") from None
