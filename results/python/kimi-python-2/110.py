import re

from runtime import HttpError


def handle(args, request, response):
    if "title" not in args:
        raise HttpError(400, "Missing mandatory argument: title")

    title = args["title"]
    if not isinstance(title, str):
        raise HttpError(400, "Argument 'title' must be a string")

    slug = re.sub(r"[^a-z0-9]+", "-", title.lower())
    slug = slug.strip("-")

    return slug
