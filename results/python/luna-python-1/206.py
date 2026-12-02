import hashlib
import hmac
import secrets

from runtime import HttpError


def handle(args, request, response):
    password = args.get("password")
    attempt = args.get("attempt")

    if not isinstance(password, str):
        raise HttpError(400, "password must be a string")
    if not isinstance(attempt, str):
        raise HttpError(400, "attempt must be a string")

    salt = secrets.token_bytes(16)
    hashed = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    attempted_hash = hashlib.scrypt(attempt.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)

    return {"match": hmac.compare_digest(hashed, attempted_hash)}
