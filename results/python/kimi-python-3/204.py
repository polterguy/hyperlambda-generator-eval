import hashlib
import os

from runtime import HttpError, path, virtual, db_path, log
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def _derive_key(password: str) -> bytes:
    return hashlib.sha256(password.encode("utf-8")).digest()


def _encrypt(text: str, password: str) -> bytes:
    key = _derive_key(password)
    iv = os.urandom(16)
    padder = padding.PKCS7(algorithms.AES.block_size).padder()
    padded = padder.update(text.encode("utf-8")) + padder.finalize()
    encryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
    ciphertext = encryptor.update(padded) + encryptor.finalize()
    return iv + ciphertext


def _decrypt(data: bytes, password: str) -> str:
    key = _derive_key(password)
    iv, ciphertext = data[:16], data[16:]
    decryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
    padded = decryptor.update(ciphertext) + decryptor.finalize()
    unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
    plain = unpadder.update(padded) + unpadder.finalize()
    return plain.decode("utf-8")


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "Missing or invalid mandatory argument: text")
    password = args.get("password")
    if not isinstance(password, str):
        raise HttpError(400, "Missing or invalid mandatory argument: password")

    encrypted = _encrypt(text, password)
    decrypted = _decrypt(encrypted, password)
    return decrypted
