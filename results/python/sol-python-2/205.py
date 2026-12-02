import os

from cryptography.exceptions import InvalidTag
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
    values = {}
    for name in ("text", "password", "other_password"):
        value = args.get(name)
        if not isinstance(value, str):
            raise HttpError(400, f"{name} is required and must be a string")
        try:
            values[name] = value.encode("utf-8")
        except UnicodeEncodeError:
            raise HttpError(400, f"{name} must contain valid Unicode") from None

    salt = os.urandom(16)
    nonce = os.urandom(12)
    encryptor = AESGCM(_derive_key(values["password"], salt))
    ciphertext = encryptor.encrypt(nonce, values["text"], None)

    decryptor = AESGCM(_derive_key(values["other_password"], salt))
    try:
        plaintext = decryptor.decrypt(nonce, ciphertext, None)
    except InvalidTag:
        return {"ok": False}

    return {"ok": True, "text": plaintext.decode("utf-8")}
