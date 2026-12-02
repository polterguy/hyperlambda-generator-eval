from runtime import HttpError
from cryptography.hazmat.primitives.asymmetric import rsa, padding


def handle(args, request, response):
    text = args.get("text")
    if text is None:
        raise HttpError(400, "Missing mandatory argument: text")
    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string")

    # Generate a 1024-bit RSA key pair.
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    data = text.encode("utf-8")
    key_bytes = private_key.key_size // 8  # 128 bytes for 1024 bits
    max_plain_chunk = key_bytes - 11  # PKCS#1 v1.5 padding overhead

    # Encrypt with the public key (chunked so any text length works).
    encrypted = b"".join(
        public_key.encrypt(data[i:i + max_plain_chunk], padding.PKCS1v15())
        for i in range(0, len(data), max_plain_chunk)
    )

    # Decrypt with the private key.
    decrypted = b"".join(
        private_key.decrypt(encrypted[i:i + key_bytes], padding.PKCS1v15())
        for i in range(0, len(encrypted), key_bytes)
    )

    return decrypted.decode("utf-8")
