from runtime import HttpError


def handle(args, request, response):
    theme = args.get("theme")
    if not isinstance(theme, str):
        raise HttpError(400, "theme is required and must be a string")

    response.set_cookie("theme", theme, http_only=True)
    return {"ok": True}
