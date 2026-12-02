import bcrypt

from runtime import HttpError


def handle(args, request, response):
    password = args.get("password")
    attempt = args.get("attempt")

    if not isinstance(password, str):
        raise HttpError(400, 'Missing or invalid mandatory argument "password": must be a string.')
    if not isinstance(attempt, str):
        raise HttpError(400, 'Missing or invalid mandatory argument "attempt": must be a string.')

    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    match = bcrypt.checkpw(attempt.encode("utf-8"), hashed)

    return {"match": bool(match)}
