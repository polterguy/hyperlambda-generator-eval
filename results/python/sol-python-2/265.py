import html

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "The 'text' argument is required and must be a string.")

    encoded = html.escape(text, quote=True)
    return {"encoded": encoded, "decoded": html.unescape(encoded)}
