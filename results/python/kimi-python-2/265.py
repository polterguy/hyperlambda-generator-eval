import html

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    text = args.get("text")
    if text is None:
        raise HttpError(400, "Missing mandatory argument: text")
    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string")

    encoded = html.escape(text)
    decoded = html.unescape(encoded)

    return {"encoded": encoded, "decoded": decoded}
