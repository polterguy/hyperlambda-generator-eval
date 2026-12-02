from runtime import HttpError
from markdownify import markdownify


def handle(args, request, response):
    html = args.get("html")
    if html is None:
        raise HttpError(400, "Missing mandatory argument: html")
    if not isinstance(html, str):
        raise HttpError(400, "Argument 'html' must be a string")

    return markdownify(html)
