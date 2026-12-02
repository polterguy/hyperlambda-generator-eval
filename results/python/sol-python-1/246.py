from runtime import HttpError


def handle(args, request, response):
    username = args.get("username")
    if not isinstance(username, str) or not 3 <= len(username) <= 12:
        raise HttpError(400, "username must be a string between 3 and 12 characters long.")
    return {"username": username}
