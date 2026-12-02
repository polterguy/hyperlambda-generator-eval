from runtime import HttpError

import html2text


def handle(args, request, response):
    if "html" not in args:
        raise HttpError(400, "Missing mandatory argument: html")

    html = args["html"]
    if not isinstance(html, str):
        raise HttpError(400, "Argument 'html' must be a string")

    converter = html2text.HTML2Text()
    converter.ignore_links = False
    converter.ignore_images = False
    converter.body_width = 0

    return converter.handle(html)
