import hashlib
import hmac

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
        raise HttpError(400, "message must contain valid Unicode")

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()
    public_der = public_key.public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    fingerprint = hashlib.sha256(public_der).digest()

    # The signed payload starts with the fixed-length fingerprint.
    payload = fingerprint + message_bytes
    pss = padding.PSS(
        mgf=padding.MGF1(hashes.SHA256()),
        salt_length=hashes.SHA256().digest_size,
    )
    signature = private_key.sign(payload, pss, hashes.SHA256())

    verifier_key = serialization.load_der_public_key(public_der)
    try:
        verifier_key.verify(signature, payload, pss, hashes.SHA256())
    except InvalidSignature as exc:
        raise HttpError(500, "Signature verification failed") from exc

    fingerprint_size = hashlib.sha256().digest_size
    if not hmac.compare_digest(
        payload[:fingerprint_size], hashlib.sha256(public_der).digest()
    ):
        raise HttpError(500, "Public key fingerprint verification failed")

    return payload[fingerprint_size:].decode("utf-8")
