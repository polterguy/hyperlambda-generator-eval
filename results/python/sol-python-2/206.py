import hashlib
import hmac
import secrets

from runtime import HttpError


def handle(args, request, response):
    encoded = {}
    for name in ("password", "attempt"):
        value = args.get(name)
        if not isinstance(value, str):
            raise HttpError(400, f"{name} must be a string")
        try:
            encoded[name] = value.encode("utf-8")
        except UnicodeEncodeError:
            raise HttpError(400, f"{name} must contain valid Unicode") from None

    salt = secrets.token_bytes(16)
    iterations = 600_000
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", encoded["password"], salt, iterations
    )
    attempt_hash = hashlib.pbkdf2_hmac(
        "sha256", encoded["attempt"], salt, iterations
    )
    return {"match": hmac.compare_digest(password_hash, attempt_hash)}
