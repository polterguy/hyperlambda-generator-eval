import base64

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "The 'text' argument is required and must be a string.")

    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "The 'text' argument must contain valid Unicode.") from None

    return base64.b64encode(data).decode("ascii")
