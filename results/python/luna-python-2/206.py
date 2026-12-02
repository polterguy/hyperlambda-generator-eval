import bcrypt

from runtime import HttpError


def handle(args, request, response):
    password = args.get("password")
    attempt = args.get("attempt")

    if not isinstance(password, str):
        raise HttpError(400, "password must be a string")
    if not isinstance(attempt, str):
        raise HttpError(400, "attempt must be a string")

    # Pre-hash to support inputs longer than bcrypt's 72-byte limit.
    import hashlib

    password_bytes = hashlib.sha256(password.encode("utf-8")).hexdigest().encode("ascii")
    attempt_bytes = hashlib.sha256(attempt.encode("utf-8")).hexdigest().encode("ascii")

    hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return {"match": bcrypt.checkpw(attempt_bytes, hashed)}
