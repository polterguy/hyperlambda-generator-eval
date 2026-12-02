from runtime import HttpError, path, virtual, db_path, log
from cryptography.hazmat.primitives.asymmetric import rsa, padding


def handle(args, request, response):
    text = args.get("text")
    if text is None or not isinstance(text, str):
        raise HttpError(400, "Missing or invalid mandatory argument: text")

    # Generate a 1024-bit RSA key pair.
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    data = text.encode("utf-8")

    # Encrypt with the public key.
    try:
        ciphertext = public_key.encrypt(data, padding.PKCS1v15())
    except ValueError:
        raise HttpError(400, "Text is too long to encrypt with a 1024-bit RSA key")

    # Decrypt with the private key.
    plaintext = private_key.decrypt(ciphertext, padding.PKCS1v15())

    # Return the decrypted text as a plain value.
    return plaintext.decode("utf-8")
