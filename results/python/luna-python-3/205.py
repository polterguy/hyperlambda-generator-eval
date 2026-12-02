from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.hashes import SHA256
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import os

from runtime import HttpError


def _key(password: str, salt: bytes) -> bytes:
    return PBKDF2HMAC(
        algorithm=SHA256(),
        length=32,
        salt=salt,
        iterations=200_000,
    ).derive(password.encode("utf-8"))


def handle(args, request, response):
    for name in ("text", "password", "other_password"):
        if name not in args or not isinstance(args[name], str):
            raise HttpError(400, f"{name} must be a string")

    text = args["text"]
    salt = os.urandom(16)
    nonce = os.urandom(12)
    ciphertext = AESGCM(_key(args["password"], salt)).encrypt(
        nonce, text.encode("utf-8"), None
    )

    try:
        decrypted = AESGCM(_key(args["other_password"], salt)).decrypt(
            nonce, ciphertext, None
        ).decode("utf-8")
        ok = decrypted == text
    except Exception:
        ok = False

    return {"ok": ok}
