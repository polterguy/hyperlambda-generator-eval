import re

from runtime import HttpError


def handle(args, request, response):
    title = args.get("title")
    if title is None or not isinstance(title, str):
        raise HttpError(400, "Missing or invalid mandatory argument: title")

    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug
