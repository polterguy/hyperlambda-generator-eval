from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from runtime import HttpError


def _encode_string(name, value):
    if not isinstance(value, str):
        raise HttpError(400, f"{name} must be a string")
    try:
        return value.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, f"{name} must contain valid Unicode") from None


def handle(args, request, response):
    if "message" not in args:
        raise HttpError(400, "message is required")

    message = _encode_string("message", args["message"])
    candidate = (
        _encode_string("tampered", args["tampered"])
        if "tampered" in args
        else message
    )

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    scheme = padding.PKCS1v15()
    digest = hashes.SHA256()
    signature = private_key.sign(message, scheme, digest)

    try:
        private_key.public_key().verify(signature, candidate, scheme, digest)
    except InvalidSignature:
        return {"valid": False}
    return {"valid": True}
