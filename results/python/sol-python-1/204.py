import os

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from runtime import HttpError


def _derive_key(password, salt):
    return PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=600_000,
    ).derive(password)


def handle(args, request, response):
    encoded = {}
    for name in ("text", "password"):
        value = args.get(name)
        if not isinstance(value, str):
            raise HttpError(400, f"{name} is required and must be a string.")
        try:
            encoded[name] = value.encode("utf-8")
        except UnicodeEncodeError:
            raise HttpError(400, f"{name} must contain valid Unicode.") from None

    salt = os.urandom(16)
    nonce = os.urandom(12)
    cipher = AESGCM(_derive_key(encoded["password"], salt))
    ciphertext = cipher.encrypt(nonce, encoded["text"], None)
    plaintext = cipher.decrypt(nonce, ciphertext, None)

    response.headers["Content-Type"] = "text/plain; charset=utf-8"
    response.headers["Cache-Control"] = "no-store"
    return plaintext.decode("utf-8")
