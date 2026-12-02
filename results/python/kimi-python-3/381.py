from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, "Missing or invalid mandatory argument: message")

    try:
        raise HttpError(418, message)
    except HttpError as e:
        status = getattr(e, "status", 418)
        text = getattr(e, "message", None)
        if text is None:
            text = e.args[0] if e.args else str(e)
        return {
            "message": text,
            "status": status,
            "public": isinstance(e, HttpError),
        }
