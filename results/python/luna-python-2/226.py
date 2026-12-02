from markdownify import markdownify
from runtime import HttpError


def handle(args, request, response):
    html = args.get("html")
    if not isinstance(html, str):
        raise HttpError(400, "Missing or invalid required argument: html")
    return markdownify(html)
