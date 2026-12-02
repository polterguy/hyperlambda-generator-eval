from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    # Validate the mandatory "message" argument.
    message = args.get("message")
    if message is None:
        raise HttpError(400, "Missing mandatory argument: message")
    if not isinstance(message, str):
        raise HttpError(400, "Argument 'message' must be a string")

    # Create an RSA key pair with a strength of 1024 bits.
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    # Compute the fingerprint of the key (SHA-256 over the DER public key).
    public_der = public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    digest = hashes.Hash(hashes.SHA256())
    digest.update(public_der)
    fingerprint = digest.finalize().hex()

    # Build the signed result: the key fingerprint is included together
    # with the message. The fingerprint is a fixed-length hex string, so
    # the message can be recovered by stripping that prefix.
    signed_result = fingerprint + message
    signed_bytes = signed_result.encode("utf-8")

    # Sign with the private key.
    signature = private_key.sign(
        signed_bytes,
        padding.PKCS1v15(),
        hashes.SHA256(),
    )

    # Verify the signed result with the public key.
    try:
        public_key.verify(
            signature,
            signed_bytes,
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
    except Exception:
        log("error", "RSA signature verification failed")
        raise HttpError(500, "Signature verification failed")

    log("debug", "Message signed and verified", fingerprint=fingerprint)

    # Return the verified message as a plain value.
    return signed_result[len(fingerprint):]
