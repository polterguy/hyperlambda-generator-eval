from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidSignature

from runtime import HttpError


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, "argument 'message' is mandatory and must be a string")

    tampered = args.get("tampered")
    if tampered is not None and not isinstance(tampered, str):
        raise HttpError(400, "argument 'tampered' must be a string")

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    signature = private_key.sign(
        message.encode("utf-8"),
        padding.PKCS1v15(),
        hashes.SHA256(),
    )

    candidate = tampered if tampered is not None else message

    try:
        public_key.verify(
            signature,
            candidate.encode("utf-8"),
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
        valid = True
    except InvalidSignature:
        valid = False

    return {"valid": valid}
