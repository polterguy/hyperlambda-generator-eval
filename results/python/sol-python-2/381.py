from runtime import HttpError


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, "message is required and must be a string")

    try:
        raise HttpError(418, message)
    except HttpError as error:
        return {
            "message": getattr(error, "message", message),
            "status": getattr(error, "status", 418),
            "public": True,
        }
