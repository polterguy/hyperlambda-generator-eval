import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

from runtime import HttpError


def _derive_key(password: str, salt: bytes) -> bytes:
    return PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=600_000,
    ).derive(password.encode("utf-8"))


def handle(args, request, response):
    values = {}
    for name in ("text", "password", "other_password"):
        value = args.get(name)
        if not isinstance(value, str):
            raise HttpError(400, f"{name} must be a string")
        values[name] = value

    salt = os.urandom(16)
    nonce = os.urandom(12)
    ciphertext = AESGCM(_derive_key(values["password"], salt)).encrypt(
        nonce, values["text"].encode("utf-8"), None
    )

    try:
        plaintext = AESGCM(_derive_key(values["other_password"], salt)).decrypt(
            nonce, ciphertext, None
        ).decode("utf-8")
        return {"ok": True, "text": plaintext}
    except (InvalidTag, UnicodeDecodeError):
        return {"ok": False, "text": None}
