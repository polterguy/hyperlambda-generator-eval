from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "text" not in args:
        raise HttpError(400, "Missing mandatory argument: text")

    text = args["text"]

    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string")

    normalized = text.lower()
    return normalized == normalized[::-1]
