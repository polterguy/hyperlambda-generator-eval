from runtime import HttpError, path, virtual, db_path, log

import hashlib
import os

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


NONCE_SIZE = 12
TAG_SIZE = 16


def _key_from_password(password: str) -> bytes:
    return hashlib.sha256(password.encode("utf-8")).digest()


def _encrypt(text: str, password: str) -> bytes:
    key = _key_from_password(password)
    nonce = os.urandom(NONCE_SIZE)
    encryptor = Cipher(algorithms.AES(key), modes.GCM(nonce)).encryptor()
    ciphertext = encryptor.update(text.encode("utf-8")) + encryptor.finalize()
    return nonce + encryptor.tag + ciphertext


def _decrypt(blob: bytes, password: str) -> str:
    key = _key_from_password(password)
    nonce = blob[:NONCE_SIZE]
    tag = blob[NONCE_SIZE:NONCE_SIZE + TAG_SIZE]
    ciphertext = blob[NONCE_SIZE + TAG_SIZE:]
    decryptor = Cipher(algorithms.AES(key), modes.GCM(nonce, tag)).decryptor()
    plaintext = decryptor.update(ciphertext) + decryptor.finalize()
    return plaintext.decode("utf-8")


def handle(args, request, response):
    for name in ("text", "password", "other_password"):
        if name not in args:
            raise HttpError(400, f"Missing mandatory argument: {name}")
        if not isinstance(args[name], str):
            raise HttpError(400, f"Argument must be a string: {name}")

    text = args["text"]
    password = args["password"]
    other_password = args["other_password"]

    encrypted = _encrypt(text, password)

    ok = False
    try:
        ok = _decrypt(encrypted, other_password) == text
    except Exception:
        ok = False

    return {"ok": ok}
