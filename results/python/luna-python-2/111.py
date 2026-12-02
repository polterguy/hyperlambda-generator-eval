import hashlib

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "text must be a string")
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
