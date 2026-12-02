import hashlib
import json

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, '"message" must be a string')

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    public_der = public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    fingerprint = hashlib.sha256(public_der).hexdigest()

    signed_result = {
        "message": message,
        "fingerprint": fingerprint,
    }
    payload = json.dumps(
        signed_result, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")

    signature = private_key.sign(
        payload,
        padding.PKCS1v15(),
        hashes.SHA256(),
    )

    public_key.verify(
        signature,
        payload,
        padding.PKCS1v15(),
        hashes.SHA256(),
    )

    return message
