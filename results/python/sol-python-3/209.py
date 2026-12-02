from hashlib import sha256
from hmac import compare_digest

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from runtime import HttpError


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, "message is required and must be a string")
    try:
        message_bytes = message.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "message must contain valid Unicode") from None

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()
    public_key_der = public_key.public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    fingerprint = sha256(public_key_der).digest()

    # The fixed-length fingerprint prefixes the message inside the signed payload.
    payload = fingerprint + message_bytes
    scheme = padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=hashes.SHA256().digest_size,
    )
    signature = private_key.sign(payload, scheme, hashes.SHA256())

    try:
        public_key.verify(signature, payload, scheme, hashes.SHA256())
    except InvalidSignature:
        raise HttpError(500, "Signature verification failed") from None

    length = len(fingerprint)
    if not compare_digest(payload[:length], fingerprint):
        raise HttpError(500, "Key fingerprint verification failed")

    return payload[length:].decode("utf-8")
