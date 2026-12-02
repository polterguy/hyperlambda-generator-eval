import base64

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "text must be a string")
    return base64.b64encode(text.encode("utf-8")).decode("ascii")
