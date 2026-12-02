from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    message = args.get("message")
    if message is None or not isinstance(message, str):
        raise HttpError(400, 'Mandatory argument "message" is missing or is not a string')

    try:
        raise HttpError(418, message)
    except HttpError as error:
        error_message = getattr(error, "message", None)
        if error_message is None:
            error_message = str(error)
        error_status = getattr(error, "status", 418)
        return {
            "message": error_message,
            "status": error_status,
            "public": isinstance(error, HttpError),
        }
