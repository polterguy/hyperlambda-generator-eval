import hashlib
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from runtime import HttpError


def _derive_key(password):
    # Derive a fixed-length 256-bit AES key from the password string.
    return hashlib.sha256(password.encode("utf-8")).digest()


def _require_string(args, name):
    value = args.get(name)
    if not isinstance(value, str):
        raise HttpError(400, f'argument "{name}" is mandatory and must be a string')
    return value


def handle(args, request, response):
    text = _require_string(args, "text")
    password = _require_string(args, "password")
    other_password = _require_string(args, "other_password")

    # Encrypt the text with AES-GCM using the first password.
    nonce = os.urandom(12)
    ciphertext = AESGCM(_derive_key(password)).encrypt(
        nonce, text.encode("utf-8"), None
    )

    # Try to decrypt with the other password. AES-GCM authentication
    # makes decryption with a wrong key throw.
    ok = False
    try:
        plaintext = AESGCM(_derive_key(other_password)).decrypt(
            nonce, ciphertext, None
        )
        ok = plaintext.decode("utf-8") == text
    except Exception:
        ok = False

    return {"ok": ok}
