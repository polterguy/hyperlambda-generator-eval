import hashlib

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, "mandatory argument 'message' is missing or is not a string")

    # Generate a 1024-bit RSA key pair.
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    # Fingerprint of the public key (SHA-256 over its DER encoding).
    public_der = public_key.public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    fingerprint = hashlib.sha256(public_der).hexdigest()

    # The signed result embeds the key fingerprint alongside the message.
    signed_payload = fingerprint + ":" + message
    signed_bytes = signed_payload.encode("utf-8")

    signature = private_key.sign(signed_bytes, padding.PKCS1v15(), hashes.SHA256())

    # Verify the signed result with the public key.
    try:
        public_key.verify(signature, signed_bytes, padding.PKCS1v15(), hashes.SHA256())
    except Exception:
        raise HttpError(500, "signature verification failed")

    verified_fingerprint, _, verified_message = signed_payload.partition(":")
    if verified_fingerprint != fingerprint:
        raise HttpError(500, "key fingerprint mismatch after verification")

    log("info", "message signed and verified", fingerprint=fingerprint)
    return verified_message
