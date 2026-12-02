from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    theme = args.get("theme")
    if not isinstance(theme, str):
        raise HttpError(400, "Missing or invalid mandatory argument: theme")

    response.set_cookie("theme", theme, http_only=True)

    return {"ok": True}
