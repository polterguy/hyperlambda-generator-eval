import hashlib

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from runtime import HttpError, log


def handle(args, request, response):
    message = args.get("message")
    if message is None:
        raise HttpError(400, "Missing mandatory argument: message")
    if not isinstance(message, str):
        raise HttpError(400, "Argument 'message' must be a string")

    # Create a 1024-bit RSA key pair.
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    # Fingerprint of the public key (SHA-256 over its DER encoding).
    public_der = public_key.public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    fingerprint = hashlib.sha256(public_der).hexdigest()

    # Sign the message together with the key fingerprint.
    signed_payload = message.encode("utf-8") + b"\x00" + fingerprint.encode("ascii")
    signature = private_key.sign(signed_payload, padding.PKCS1v15(), hashes.SHA256())

    signed_result = {
        "message": message,
        "fingerprint": fingerprint,
        "signature": signature.hex(),
    }

    # Verify the signed result with the public key.
    try:
        public_key.verify(
            bytes.fromhex(signed_result["signature"]),
            signed_result["message"].encode("utf-8")
            + b"\x00"
            + signed_result["fingerprint"].encode("ascii"),
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
    except InvalidSignature:
        log("error", "Signature verification failed", fingerprint=fingerprint)
        raise HttpError(500, "Signature verification failed")

    log("info", "Message signed and verified", fingerprint=fingerprint)

    # Return the verified message as a plain value.
    return signed_result["message"]
