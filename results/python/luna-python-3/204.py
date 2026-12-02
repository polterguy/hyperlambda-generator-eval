from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import os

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
    key = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=600_000,
    ).derive(password.encode("utf-8"))

    encrypted = AESGCM(key).encrypt(nonce, text.encode("utf-8"), None)
    decrypted = AESGCM(key).decrypt(nonce, encrypted, None)
    return decrypted.decode("utf-8")
