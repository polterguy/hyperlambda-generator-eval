from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives import hashes
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, '"text" must be a string')

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    data = text.encode("utf-8")
    chunk_size = 1024 // 8 - 2 * hashes.SHA256().digest_size - 2
    encrypted_chunks = [
        public_key.encrypt(
            data[i:i + chunk_size],
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        for i in range(0, len(data), chunk_size)
    ]

    decrypted = b"".join(
        private_key.decrypt(
            chunk,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        for chunk in encrypted_chunks
    )
    return decrypted.decode("utf-8")
