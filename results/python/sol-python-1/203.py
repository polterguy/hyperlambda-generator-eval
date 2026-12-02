import hashlib
import hmac
import os

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from runtime import HttpError


_CONTEXT = b"rsa-signed-message-v1\x00"


def _fingerprint(public_key):
    encoded = public_key.public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(encoded).digest()


def _oaep():
    return padding.OAEP(
        mgf=padding.MGF1(hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=_CONTEXT,
    )


def _pss():
    return padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=hashes.SHA256().digest_size,
    )


def _encrypt_and_sign(message, receiver_public, sender_private):
    fingerprint = _fingerprint(sender_private.public_key())
    context = _CONTEXT + fingerprint
    signature = sender_private.sign(context + message, _pss(), hashes.SHA256())

    # Hybrid encryption supports messages larger than RSA-OAEP can hold.
    content_key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    wrapped_key = receiver_public.encrypt(content_key, _oaep())
    ciphertext = AESGCM(content_key).encrypt(
        nonce, signature + message, context
    )
    return fingerprint, wrapped_key, nonce, ciphertext


def _decrypt_and_verify(envelope, receiver_private, sender_public):
    fingerprint, wrapped_key, nonce, ciphertext = envelope
    if not hmac.compare_digest(fingerprint, _fingerprint(sender_public)):
        raise ValueError("Sender key fingerprint does not match")

    context = _CONTEXT + fingerprint
    content_key = receiver_private.decrypt(wrapped_key, _oaep())
    payload = AESGCM(content_key).decrypt(nonce, ciphertext, context)
    signature_size = (sender_public.key_size + 7) // 8
    signature, message = payload[:signature_size], payload[signature_size:]
    sender_public.verify(signature, context + message, _pss(), hashes.SHA256())
    return message


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, "message is required and must be a string")
    try:
        encoded = message.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise HttpError(400, "message must contain valid Unicode") from exc

    # Use the requested legacy key size; new production systems should use
    # at least 2048-bit RSA keys.
    receiver_private = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    sender_private = rsa.generate_private_key(public_exponent=65537, key_size=1024)

    envelope = _encrypt_and_sign(encoded, receiver_private.public_key(), sender_private)
    decrypted = _decrypt_and_verify(envelope, receiver_private, sender_private.public_key())
    return decrypted.decode("utf-8")
