from markdownify import markdownify
from runtime import HttpError


def handle(args, request, response):
    html = args.get("html")
    if not isinstance(html, str):
        raise HttpError(400, "The 'html' argument is required and must be a string.")

    return markdownify(html, heading_style="ATX")
