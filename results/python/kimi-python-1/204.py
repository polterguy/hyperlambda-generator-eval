import os

from cryptography.hazmat.primitives import hashes, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from runtime import HttpError

_PBKDF2_ITERATIONS = 100_000
_SALT_SIZE = 16
_IV_SIZE = 16


def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=_PBKDF2_ITERATIONS,
    )
    return kdf.derive(password.encode("utf-8"))


def _encrypt(text: str, password: str) -> bytes:
    salt = os.urandom(_SALT_SIZE)
    iv = os.urandom(_IV_SIZE)
    key = _derive_key(password, salt)

    padder = padding.PKCS7(algorithms.AES.block_size).padder()
    padded = padder.update(text.encode("utf-8")) + padder.finalize()

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(padded) + encryptor.finalize()

    return salt + iv + ciphertext


def _decrypt(data: bytes, password: str) -> str:
    salt = data[:_SALT_SIZE]
    iv = data[_SALT_SIZE:_SALT_SIZE + _IV_SIZE]
    ciphertext = data[_SALT_SIZE + _IV_SIZE:]
    key = _derive_key(password, salt)

    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    decryptor = cipher.decryptor()
    padded = decryptor.update(ciphertext) + decryptor.finalize()

    unpadder = padding.PKCS7(algorithms.AES.block_size).unpadder()
    plaintext = unpadder.update(padded) + unpadder.finalize()

    return plaintext.decode("utf-8")


def handle(args, request, response):
    text = args.get("text")
    password = args.get("password")

    if not isinstance(text, str):
        raise HttpError(400, 'Mandatory argument "text" is missing or is not a string.')
    if not isinstance(password, str):
        raise HttpError(400, 'Mandatory argument "password" is missing or is not a string.')

    encrypted = _encrypt(text, password)
    decrypted = _decrypt(encrypted, password)

    return decrypted
