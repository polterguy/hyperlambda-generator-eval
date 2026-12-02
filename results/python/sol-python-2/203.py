import hashlib
import hmac
import os
from typing import NamedTuple

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from runtime import HttpError


class Envelope(NamedTuple):
    fingerprint: bytes
    wrapped_key: bytes
    nonce: bytes
    ciphertext: bytes
    signature: bytes


def _fingerprint(public_key):
    der = public_key.public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(der).digest()


def _oaep():
    return padding.OAEP(
        mgf=padding.MGF1(hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None,
    )


def _pss():
    return padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=32)


def _signed_data(fingerprint, wrapped_key, nonce, ciphertext):
    return b"rsa-aes-envelope-v1\x00" + b"".join(
        len(field).to_bytes(8, "big") + field
        for field in (fingerprint, wrapped_key, nonce, ciphertext)
    )


def _encrypt_and_sign(plaintext, receiver_public, sender_private):
    fingerprint = _fingerprint(sender_private.public_key())
    key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    wrapped_key = receiver_public.encrypt(key, _oaep())
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, fingerprint)
    signature = sender_private.sign(
        _signed_data(fingerprint, wrapped_key, nonce, ciphertext),
        _pss(),
        hashes.SHA256(),
    )
    return Envelope(fingerprint, wrapped_key, nonce, ciphertext, signature)


def _decrypt_and_verify(envelope, receiver_private, sender_public):
    fingerprint, wrapped_key, nonce, ciphertext, signature = envelope
    if not hmac.compare_digest(fingerprint, _fingerprint(sender_public)):
        raise ValueError("Sender key fingerprint does not match")

    sender_public.verify(
        signature,
        _signed_data(fingerprint, wrapped_key, nonce, ciphertext),
        _pss(),
        hashes.SHA256(),
    )
    key = receiver_private.decrypt(wrapped_key, _oaep())
    return AESGCM(key).decrypt(nonce, ciphertext, fingerprint)


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, "message is required and must be a string")
    try:
        plaintext = message.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "message must contain valid Unicode") from None

    # Use 1024-bit RSA as requested; it is not recommended for production.
    receiver_private = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    sender_private = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    envelope = _encrypt_and_sign(
        plaintext, receiver_private.public_key(), sender_private
    )
    decrypted = _decrypt_and_verify(
        envelope, receiver_private, sender_private.public_key()
    )
    return decrypted.decode("utf-8")
