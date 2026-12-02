from runtime import HttpError
from cryptography.hazmat.primitives.asymmetric import rsa, padding


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "mandatory argument 'text' is missing or invalid")

    data = text.encode("utf-8")

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    pad = padding.PKCS1v15()
    key_bytes = 1024 // 8
    chunk_size = key_bytes - 11  # max payload per RSA/PKCS1v15 block

    encrypted = b"".join(
        public_key.encrypt(data[i:i + chunk_size], pad)
        for i in range(0, len(data), chunk_size)
    )

    decrypted = b"".join(
        private_key.decrypt(encrypted[i:i + key_bytes], pad)
        for i in range(0, len(encrypted), key_bytes)
    )

    return decrypted.decode("utf-8")
