from runtime import HttpError


def handle(args, request, response):
    theme = args.get("theme")
    if theme is None:
        raise HttpError(400, "Missing mandatory argument: theme")
    if not isinstance(theme, str):
        raise HttpError(400, "Argument theme must be a string")

    response.set_cookie("theme", theme, http_only=True)

    return {"ok": True}
