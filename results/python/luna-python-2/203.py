from runtime import HttpError, path, virtual, db_path, log

import os

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


def handle(args, request, response):
    if "message" not in args or not isinstance(args["message"], str):
        raise HttpError(400, '"message" is required and must be a string')

    message = args["message"].encode("utf-8")

    receiver_private = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    sender_private = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    receiver_public = receiver_private.public_key()
    sender_public = sender_private.public_key()

    sender_public_der = sender_public.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    fingerprint = hashes.Hash(hashes.SHA256())
    fingerprint.update(sender_public_der)
    sender_fingerprint = fingerprint.finalize()

    aes_key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    ciphertext = AESGCM(aes_key).encrypt(nonce, message, sender_fingerprint)
    encrypted_key = receiver_public.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    signature = sender_private.sign(
        sender_fingerprint + message,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
        hashes.SHA256(),
    )

    decrypted_key = receiver_private.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    decrypted_message = AESGCM(decrypted_key).decrypt(
        nonce, ciphertext, sender_fingerprint
    )

    try:
        sender_public.verify(
            signature,
            sender_fingerprint + decrypted_message,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
            hashes.SHA256(),
        )
    except Exception:
        raise HttpError(500, "Signature verification failed")

    return decrypted_message.decode("utf-8")
