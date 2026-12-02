import bcrypt

from runtime import HttpError


def handle(args, request, response):
    password = args.get("password")
    attempt = args.get("attempt")

    if not isinstance(password, str):
        raise HttpError(400, "Missing or invalid mandatory argument: password")
    if not isinstance(attempt, str):
        raise HttpError(400, "Missing or invalid mandatory argument: attempt")

    try:
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
        match = bcrypt.checkpw(attempt.encode("utf-8"), hashed)
    except ValueError as exc:
        raise HttpError(400, f"Invalid password input: {exc}")

    return {"match": bool(match)}
