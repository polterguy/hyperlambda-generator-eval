import hashlib
import json

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from runtime import HttpError


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, "message must be a string")

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    public_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    fingerprint = hashlib.sha256(public_bytes).hexdigest()

    signed_result = json.dumps(
        {"message": message, "fingerprint": fingerprint},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")

    signature = private_key.sign(
        signed_result,
        padding.PKCS1v15(),
        hashes.SHA256(),
    )

    public_key.verify(signature, signed_result, padding.PKCS1v15(), hashes.SHA256())
    verified_result = json.loads(signed_result.decode("utf-8"))

    if verified_result["fingerprint"] != fingerprint:
        raise HttpError(400, "Key fingerprint verification failed")

    return verified_result["message"]
