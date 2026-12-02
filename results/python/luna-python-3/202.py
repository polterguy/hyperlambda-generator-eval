from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.exceptions import InvalidSignature
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "message" not in args or not isinstance(args["message"], str):
        raise HttpError(400, "message must be a string")

    if "tampered" in args and not isinstance(args["tampered"], str):
        raise HttpError(400, "tampered must be a string")

    message = args["message"].encode("utf-8")
    verification_message = args.get("tampered", args["message"]).encode("utf-8")

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    signature = private_key.sign(message, padding.PKCS1v15(), hashes.SHA256())

    try:
        public_key.verify(signature, verification_message, padding.PKCS1v15(), hashes.SHA256())
        valid = True
    except InvalidSignature:
        valid = False

    return {"valid": valid}
