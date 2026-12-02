from runtime import HttpError, path, virtual, db_path, log

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, '"text" is required and must be a string')

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()

    raw = text.encode("utf-8")
    # OAEP with SHA-256 allows up to 62 bytes per RSA block for a 1024-bit key.
    chunk_size = 1024 // 8 - 2 * hashes.SHA256().digest_size - 2
    chunks = [raw[i:i + chunk_size] for i in range(0, len(raw), chunk_size)] or [b""]

    encrypted = [
        public_key.encrypt(
            chunk,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        for chunk in chunks
    ]
    decrypted = b"".join(
        private_key.decrypt(
            block,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        for block in encrypted
    )

    return decrypted.decode("utf-8")
