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
    password_hash = hashlib.scrypt(
        encoded["password"], salt=salt, n=2**17, r=8, p=1,
        maxmem=256 * 1024 * 1024, dklen=32,
    )
    attempt_hash = hashlib.scrypt(
        encoded["attempt"], salt=salt, n=2**17, r=8, p=1,
        maxmem=256 * 1024 * 1024, dklen=32,
    )
    return {"match": hmac.compare_digest(password_hash, attempt_hash)}
