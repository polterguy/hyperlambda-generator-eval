from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    username = args.get("username")
    if username is None:
        raise HttpError(400, "Missing mandatory argument: username")
    if not isinstance(username, str):
        raise HttpError(400, "Argument 'username' must be a string")
    if not 3 <= len(username) <= 12:
        raise HttpError(400, "Argument 'username' must be between 3 and 12 characters long")
    return {"username": username}
