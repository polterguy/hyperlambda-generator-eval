import hashlib
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    password = args.get("password")

    if not isinstance(text, str):
        raise HttpError(400, "text must be a string")
    if not isinstance(password, str):
        raise HttpError(400, "password must be a string")

    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, 310_000, dklen=32
    )

    aes = AESGCM(key)
    encrypted = aes.encrypt(nonce, text.encode("utf-8"), None)
    decrypted = aes.decrypt(nonce, encrypted, None)

    return decrypted.decode("utf-8")
