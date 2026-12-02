import html

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "text must be a string")

    encoded = html.escape(text)
    decoded = html.unescape(encoded)
    return {"encoded": encoded, "decoded": decoded}
