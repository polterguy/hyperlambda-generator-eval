import base64

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if text is None or not isinstance(text, str):
        raise HttpError(400, "Missing or invalid mandatory argument: text")
    return base64.b64encode(text.encode("utf-8")).decode("ascii")
