import hashlib
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from runtime import HttpError


def _require_string(args, name):
    value = args.get(name)
    if not isinstance(value, str):
        raise HttpError(400, f'Mandatory argument "{name}" is missing or not a string')
    return value


def _derive_key(password):
    return hashlib.sha256(password.encode("utf-8")).digest()


def handle(args, request, response):
    text = _require_string(args, "text")
    password = _require_string(args, "password")
    other_password = _require_string(args, "other_password")

    # Encrypt [text] with AES-256-GCM using a key derived from [password].
    nonce = os.urandom(12)
    encrypted = nonce + AESGCM(_derive_key(password)).encrypt(
        nonce, text.encode("utf-8"), None
    )

    # Try to decrypt with a key derived from [other_password]. AES-GCM
    # authentication makes decryption with a wrong password throw.
    ok = False
    try:
        decrypted = AESGCM(_derive_key(other_password)).decrypt(
            encrypted[:12], encrypted[12:], None
        )
        ok = decrypted.decode("utf-8") == text
    except Exception:
        ok = False

    return {"ok": ok}
