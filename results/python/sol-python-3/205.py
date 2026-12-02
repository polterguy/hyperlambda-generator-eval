import os

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

from runtime import HttpError


def _required_string(args, name):
    value = args.get(name)
    if not isinstance(value, str):
        raise HttpError(400, f"{name} must be a string")
    try:
        return value.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, f"{name} must contain valid Unicode") from None


def _derive_key(password, salt):
    return Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(password)


def handle(args, request, response):
    text = _required_string(args, "text")
    password = _required_string(args, "password")
    other_password = _required_string(args, "other_password")

    salt = os.urandom(16)
    nonce = os.urandom(12)
    ciphertext = AESGCM(_derive_key(password, salt)).encrypt(nonce, text, None)

    decryptor = AESGCM(_derive_key(other_password, salt))
    try:
        plaintext = decryptor.decrypt(nonce, ciphertext, None)
    except InvalidTag:
        return {"ok": False}

    return {"ok": True, "text": plaintext.decode("utf-8")}
