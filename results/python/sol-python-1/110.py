import re

from runtime import HttpError


def handle(args, request, response):
    title = args.get("title")
    if not isinstance(title, str):
        raise HttpError(400, "title is required and must be a string")

    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
