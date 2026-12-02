import hashlib

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "Mandatory argument 'text' must be a string")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
