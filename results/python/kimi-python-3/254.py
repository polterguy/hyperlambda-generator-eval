from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "theme" not in args:
        raise HttpError(400, "Missing mandatory argument: theme")
    theme = args["theme"]
    if not isinstance(theme, str):
        raise HttpError(400, "Argument 'theme' must be a string")

    response.set_cookie("theme", theme, http_only=True)

    return {"ok": True}
