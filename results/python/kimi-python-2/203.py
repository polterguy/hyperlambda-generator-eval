import hashlib
import os
import struct

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from runtime import HttpError


def _fingerprint(public_key):
    der = public_key.public_bytes(
        serialization.Encoding.DER,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    return hashlib.sha256(der).hexdigest().encode("ascii")


def _pack(fields):
    out = b""
    for field in fields:
        out += struct.pack(">I", len(field)) + field
    return out


def _unpack(data):
    fields = []
    offset = 0
    while offset < len(data):
        (length,) = struct.unpack(">I", data[offset:offset + 4])
        offset += 4
        fields.append(data[offset:offset + length])
        offset += length
    return fields


def _encrypt_and_sign(message, receiver_public_key, sender_private_key):
    fingerprint = _fingerprint(sender_private_key.public_key())
    aes_key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    ciphertext = AESGCM(aes_key).encrypt(nonce, message.encode("utf-8"), None)
    encrypted_key = receiver_public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    package = _pack([fingerprint, encrypted_key, nonce, ciphertext])
    signature = sender_private_key.sign(
        package,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )
    return _pack([package, signature])


def _decrypt_and_verify(envelope, receiver_private_key, sender_public_key):
    package, signature = _unpack(envelope)
    fingerprint, encrypted_key, nonce, ciphertext = _unpack(package)
    if fingerprint != _fingerprint(sender_public_key):
        raise ValueError("sender key fingerprint mismatch")
    sender_public_key.verify(
        signature,
        package,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )
    aes_key = receiver_private_key.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    plaintext = AESGCM(aes_key).decrypt(nonce, ciphertext, None)
    return plaintext.decode("utf-8")


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, 'argument "message" is required and must be a string')

    receiver_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    sender_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)

    envelope = _encrypt_and_sign(message, receiver_key.public_key(), sender_key)
    return _decrypt_and_verify(envelope, receiver_key, sender_key.public_key())
