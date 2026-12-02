from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from runtime import HttpError


def handle(args, request, response):
    message = args.get("message")
    if not isinstance(message, str):
        raise HttpError(400, '"message" is required and must be a string')

    receiver_private = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    sender_private = rsa.generate_private_key(public_exponent=65537, key_size=1024)

    receiver_public = receiver_private.public_key()
    sender_public = sender_private.public_key()

    sender_public_der = sender_public.public_bytes(
        encoding=serialization.Encoding.DER,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    fingerprint = hashes.Hash(hashes.SHA1())
    fingerprint.update(sender_public_der)
    sender_fingerprint = fingerprint.finalize()

    message_bytes = message.encode("utf-8")
    signed_data = sender_fingerprint + message_bytes
    signature = sender_private.sign(
        signed_data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )

    # Encrypt the message, sender fingerprint, and signature together.
    plaintext = (
        len(sender_fingerprint).to_bytes(2, "big")
        + sender_fingerprint
        + len(signature).to_bytes(4, "big")
        + signature
        + message_bytes
    )
    aes_key = AESGCM.generate_key(bit_length=256)
    nonce = AESGCM.generate_key(bit_length=128)[:12]
    ciphertext = AESGCM(aes_key).encrypt(nonce, plaintext, None)
    encrypted_key = receiver_public.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )

    # Decrypt and verify using the receiver's private key and sender's public key.
    decrypted_key = receiver_private.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    decrypted = AESGCM(decrypted_key).decrypt(nonce, ciphertext, None)

    fingerprint_length = int.from_bytes(decrypted[:2], "big")
    offset = 2
    decrypted_fingerprint = decrypted[offset : offset + fingerprint_length]
    offset += fingerprint_length
    signature_length = int.from_bytes(decrypted[offset : offset + 4], "big")
    offset += 4
    decrypted_signature = decrypted[offset : offset + signature_length]
    decrypted_message = decrypted[offset + signature_length :]

    if decrypted_fingerprint != sender_fingerprint:
        raise HttpError(500, "Sender key fingerprint verification failed")

    sender_public.verify(
        decrypted_signature,
        decrypted_fingerprint + decrypted_message,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )

    return decrypted_message.decode("utf-8")
