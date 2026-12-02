import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from runtime import HttpError


def handle(args, request, response):
    for name in ("text", "password"):
        if not isinstance(args.get(name), str):
            raise HttpError(400, f"{name} is required and must be a string")

    plaintext = args["text"].encode("utf-8", errors="surrogatepass")
    password = args["password"].encode("utf-8", errors="surrogatepass")

    salt = os.urandom(16)
    nonce = os.urandom(12)
    key = Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(password)
    aes = AESGCM(key)

    ciphertext = aes.encrypt(nonce, plaintext, None)
    return aes.decrypt(nonce, ciphertext, None).decode(
        "utf-8", errors="surrogatepass"
    )
