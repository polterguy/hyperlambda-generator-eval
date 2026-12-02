from runtime import HttpError


def handle(args, request, response):
    if "message" not in args or not isinstance(args["message"], str):
        raise HttpError(400, "message must be a string")

    try:
        raise HttpError(418, args["message"])
    except HttpError as error:
        return {
            "message": getattr(error, "message", str(error)),
            "status": 418,
            "public": True,
        }
