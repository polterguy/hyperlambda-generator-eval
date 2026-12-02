from runtime import HttpError


def handle(args, request, response):
    if "text" not in args:
        raise HttpError(400, "Missing mandatory argument: text")
    text = args["text"]
    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string")
    return "".join(
        c for c in text
        if ("a" <= c <= "z") or ("A" <= c <= "Z") or ("0" <= c <= "9")
    )
