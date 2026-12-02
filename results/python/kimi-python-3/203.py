import base64
import hashlib
import json
import os

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from runtime import HttpError


def _b64encode(data):
    return base64.b64encode(data).decode("ascii")


def _b64decode(text):
    return base64.b64decode(text.encode("ascii"))


def _fingerprint(public_key):
    der = public_key.public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(der).hexdigest()


def _encrypt_and_sign(message, receiver_public_key, sender_private_key):
    """Encrypt for the receiver and sign with the sender's key, in one operation."""
    fingerprint = _fingerprint(sender_private_key.public_key())

    # Hybrid encryption: the message is encrypted with a fresh AES key, and the
    # AES key is encrypted with the receiver's RSA public key.
    aes_key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    ciphertext = AESGCM(aes_key).encrypt(
        nonce, message.encode("utf-8"), fingerprint.encode("ascii")
    )
    encrypted_key = receiver_public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    body = {
        "encrypted_key": _b64encode(encrypted_key),
        "nonce": _b64encode(nonce),
        "ciphertext": _b64encode(ciphertext),
        "sender_fingerprint": fingerprint,
    }
    signed_data = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    signature = sender_private_key.sign(
        signed_data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )

    return {**body, "signature": _b64encode(signature)}


def _decrypt_and_verify(package, receiver_private_key, sender_public_key):
    """Verify the sender's signature and decrypt for the receiver, in one operation."""
    fingerprint = package["sender_fingerprint"]
    if fingerprint != _fingerprint(sender_public_key):
        raise ValueError("sender key does not match the signed fingerprint")

    body = {
        "encrypted_key": package["encrypted_key"],
        "nonce": package["nonce"],
        "ciphertext": package["ciphertext"],
        "sender_fingerprint": fingerprint,
    }
    signed_data = json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    sender_public_key.verify(
        _b64decode(package["signature"]),
        signed_data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )

    aes_key = receiver_private_key.decrypt(
        _b64decode(body["encrypted_key"]),
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    plaintext = AESGCM(aes_key).decrypt(
        _b64decode(body["nonce"]),
        _b64decode(body["ciphertext"]),
        fingerprint.encode("ascii"),
    )
    return plaintext.decode("utf-8")


def handle(args, request, response):
    message = args.get("message") if isinstance(args, dict) else None
    if not isinstance(message, str):
        raise HttpError(400, "mandatory argument 'message' must be a string")

    receiver_private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    sender_private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)

    package = _encrypt_and_sign(
        message, receiver_private_key.public_key(), sender_private_key
    )
    decrypted = _decrypt_and_verify(
        package, receiver_private_key, sender_private_key.public_key()
    )
    return decrypted
