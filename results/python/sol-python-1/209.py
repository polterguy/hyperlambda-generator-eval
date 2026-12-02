import hashlib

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
        raise HttpError(400, "message must be valid Unicode") from None

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()
    public_der = public_key.public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    fingerprint = hashlib.sha256(public_der).digest()

    # The fixed-length fingerprint is part of the signed payload.
    payload = fingerprint + message_bytes
    signature_padding = padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=hashes.SHA256().digest_size,
    )
    signature = private_key.sign(payload, signature_padding, hashes.SHA256())
    public_key.verify(signature, payload, signature_padding, hashes.SHA256())

    return payload[len(fingerprint):].decode("utf-8")
