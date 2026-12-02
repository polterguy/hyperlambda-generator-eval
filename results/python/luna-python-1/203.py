import base64
import hashlib
import json
import os

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from runtime import HttpError


def handle(args, request, response):
    if "message" not in args or not isinstance(args["message"], str):
        raise HttpError(400, '"message" is required and must be a string')

    message = args["message"].encode("utf-8")

    receiver_private_key = rsa.generate_private_key(
        public_exponent=65537, key_size=1024
    )
    sender_private_key = rsa.generate_private_key(
        public_exponent=65537, key_size=1024
    )

    receiver_public_key = receiver_private_key.public_key()
    sender_public_key = sender_private_key.public_key()

    sender_public_der = sender_public_key.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    fingerprint = hashlib.sha256(sender_public_der).hexdigest()

    aes_key = os.urandom(32)
    nonce = os.urandom(12)
    ciphertext = AESGCM(aes_key).encrypt(nonce, message, fingerprint.encode("ascii"))
    encrypted_aes_key = receiver_public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    envelope = {
        "fingerprint": fingerprint,
        "encrypted_key": base64.b64encode(encrypted_aes_key).decode("ascii"),
        "nonce": base64.b64encode(nonce).decode("ascii"),
        "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
    }
    signed_data = json.dumps(envelope, sort_keys=True, separators=(",", ":")).encode()
    signature = sender_private_key.sign(
        signed_data,
        padding.PKCS1v15(),
        hashes.SHA256(),
    )

    sender_fingerprint = hashlib.sha256(
        sender_public_key.public_bytes(
            encoding=serialization.Encoding.DER,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    ).hexdigest()
    if sender_fingerprint != envelope["fingerprint"]:
        raise HttpError(400, "Sender key fingerprint verification failed")

    try:
        sender_public_key.verify(
            signature,
            signed_data,
            padding.PKCS1v15(),
            hashes.SHA256(),
        )
        decrypted_aes_key = receiver_private_key.decrypt(
            base64.b64decode(envelope["encrypted_key"]),
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        plaintext = AESGCM(decrypted_aes_key).decrypt(
            base64.b64decode(envelope["nonce"]),
            base64.b64decode(envelope["ciphertext"]),
            envelope["fingerprint"].encode("ascii"),
        )
    except Exception as exc:
        raise HttpError(400, "Decryption or signature verification failed") from exc

    return plaintext.decode("utf-8")
