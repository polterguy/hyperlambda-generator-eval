from runtime import HttpError
from markdownify import markdownify as md


def handle(args, request, response):
    if not isinstance(args, dict) or "html" not in args:
        raise HttpError(400, "Missing mandatory argument: html")

    html = args["html"]
    if not isinstance(html, str):
        raise HttpError(400, "Argument 'html' must be a string")

    return md(html)
