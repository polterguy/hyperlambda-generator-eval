from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    text = args.get("text")
    if text is None:
        raise HttpError(400, "Missing mandatory argument: text")
    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string")

    return "".join(
        c for c in text
        if ("a" <= c <= "z") or ("A" <= c <= "Z") or ("0" <= c <= "9")
    )
