import base64
import hashlib
import os

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from runtime import HttpError, log


def _b64e(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _b64d(data: str) -> bytes:
    return base64.b64decode(data.encode("ascii"))


def _fingerprint(public_key) -> str:
    """SHA-256 fingerprint of the sender's public key."""
    der = public_key.public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(der).hexdigest()


def encrypt_and_sign(message: bytes, receiver_public_key, sender_private_key, sender_fingerprint: str) -> dict:
    """Encrypt with the receiver's public key and sign with the sender's
    private key, in one operation."""
    # Hybrid encryption so messages of any length fit the 1024-bit RSA key.
    aes_key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    ciphertext = AESGCM(aes_key).encrypt(nonce, message, None)
    encrypted_key = receiver_public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    payload = b"|".join([
        sender_fingerprint.encode("ascii"),
        encrypted_key,
        nonce,
        ciphertext,
    ])
    signature = sender_private_key.sign(
        payload,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )
    return {
        "fingerprint": sender_fingerprint,
        "encrypted_key": _b64e(encrypted_key),
        "nonce": _b64e(nonce),
        "ciphertext": _b64e(ciphertext),
        "signature": _b64e(signature),
    }


def decrypt_and_verify(package: dict, receiver_private_key, sender_public_keys: dict) -> bytes:
    """Decrypt with the receiver's private key and verify with the sender's
    public key, in one operation."""
    fingerprint = package["fingerprint"]
    sender_public_key = sender_public_keys.get(fingerprint)
    if sender_public_key is None:
        raise ValueError("unknown sender key fingerprint")
    encrypted_key = _b64d(package["encrypted_key"])
    nonce = _b64d(package["nonce"])
    ciphertext = _b64d(package["ciphertext"])
    signature = _b64d(package["signature"])
    payload = b"|".join([
        fingerprint.encode("ascii"),
        encrypted_key,
        nonce,
        ciphertext,
    ])
    sender_public_key.verify(
        signature,
        payload,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )
    aes_key = receiver_private_key.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    return AESGCM(aes_key).decrypt(nonce, ciphertext, None)


def handle(args, request, response):
    if not isinstance(args, dict) or "message" not in args:
        raise HttpError(400, "missing mandatory argument: message")
    message = args["message"]
    if not isinstance(message, str):
        raise HttpError(400, "argument 'message' must be a string")

    # Two 1024-bit RSA key pairs: receiver first, sender second.
    receiver_private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    sender_private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    receiver_public_key = receiver_private_key.public_key()
    sender_public_key = sender_private_key.public_key()
    sender_fingerprint = _fingerprint(sender_public_key)

    package = encrypt_and_sign(
        message.encode("utf-8"),
        receiver_public_key,
        sender_private_key,
        sender_fingerprint,
    )

    decrypted = decrypt_and_verify(
        package,
        receiver_private_key,
        {sender_fingerprint: sender_public_key},
    )

    log("info", "message encrypted, signed, decrypted and verified",
        sender_fingerprint=sender_fingerprint)

    return decrypted.decode("utf-8")
