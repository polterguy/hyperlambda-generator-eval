from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidTag
import os

from runtime import HttpError


def handle(args, request, response):
    for name in ("text", "password", "other_password"):
        if name not in args or not isinstance(args[name], str):
            raise HttpError(400, f"{name} must be a string")

    text = args["text"].encode("utf-8")
    salt = os.urandom(16)
    nonce = os.urandom(12)

    def derive_key(password):
        return PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=600_000,
        ).derive(password.encode("utf-8"))

    encrypted = AESGCM(derive_key(args["password"])).encrypt(nonce, text, None)

    try:
        decrypted = AESGCM(derive_key(args["other_password"])).decrypt(
            nonce, encrypted, None
        )
        ok = decrypted == text
    except InvalidTag:
        ok = False

    return {"ok": ok}
