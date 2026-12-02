import re

from runtime import HttpError


def handle(args, request, response):
    title = args.get("title")
    if title is None:
        raise HttpError(400, "Missing mandatory argument: title")
    if not isinstance(title, str):
        raise HttpError(400, "Argument 'title' must be a string")

    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug
