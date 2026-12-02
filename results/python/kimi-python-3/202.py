from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "message" not in args or not isinstance(args["message"], str):
        raise HttpError(400, 'Argument "message" is required and must be a string.')

    message = args["message"]

    if "tampered" in args:
        if not isinstance(args["tampered"], str):
            raise HttpError(400, 'Argument "tampered" must be a string.')
        verification_message = args["tampered"]
    else:
        verification_message = message

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    signature = private_key.sign(
        message.encode("utf-8"),
        padding.PKCS1v15(),
        hashes.SHA256(),
    )

    try:
        public_key.verify(
            signature,
            verification_message.encode("utf-8"),
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
        valid = True
    except InvalidSignature:
        valid = False

    return {"valid": valid}
