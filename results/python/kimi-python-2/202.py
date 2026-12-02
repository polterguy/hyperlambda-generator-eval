from runtime import HttpError

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.exceptions import InvalidSignature


def handle(args, request, response):
    message = args.get("message")
    if message is None:
        raise HttpError(400, "Missing mandatory argument: message")
    if not isinstance(message, str):
        raise HttpError(400, "Argument 'message' must be a string")

    tampered = args.get("tampered")
    if tampered is not None and not isinstance(tampered, str):
        raise HttpError(400, "Argument 'tampered' must be a string")

    # Generate a 1024-bit RSA key pair.
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    # Sign the message with the private key.
    signature = private_key.sign(
        message.encode("utf-8"),
        padding.PKCS1v15(),
        hashes.SHA256(),
    )

    # Verify the signature with the public key against the tampered
    # message when supplied, otherwise against the original message.
    data_to_verify = tampered if tampered is not None else message

    try:
        public_key.verify(
            signature,
            data_to_verify.encode("utf-8"),
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
        valid = True
    except InvalidSignature:
        valid = False

    return {"valid": valid}
