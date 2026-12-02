from runtime import HttpError


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, "message must be a string")

    status = 418
    try:
        raise HttpError(status, message)
    except HttpError as error:
        return {
            "message": getattr(error, "message", message),
            "status": getattr(error, "status", status),
            "public": True,
        }
