from runtime import HttpError


def handle(args, request, response):
    if "username" not in args:
        raise HttpError(400, "Missing mandatory argument: username")

    username = args["username"]

    if not isinstance(username, str):
        raise HttpError(400, "Argument 'username' must be a string")

    if not 3 <= len(username) <= 12:
        raise HttpError(400, "Argument 'username' must be between 3 and 12 characters long")

    return {"username": username}
