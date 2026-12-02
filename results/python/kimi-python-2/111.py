import hashlib

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "missing or invalid mandatory argument: text")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
