import hashlib
import hmac
import secrets

from runtime import HttpError


def handle(args, request, response):
    password = args.get("password")
    attempt = args.get("attempt")

    if not isinstance(password, str) or not isinstance(attempt, str):
        raise HttpError(400, '"password" and "attempt" must be strings')

    salt = secrets.token_bytes(16)
    password_hash = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=2**14,
        r=8,
        p=1,
    )
    attempt_hash = hashlib.scrypt(
        attempt.encode("utf-8"),
        salt=salt,
        n=2**14,
        r=8,
        p=1,
    )

    return {"match": hmac.compare_digest(password_hash, attempt_hash)}
