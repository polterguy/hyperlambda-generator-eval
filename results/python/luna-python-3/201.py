from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives import hashes
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "text" not in args or not isinstance(args["text"], str):
        raise HttpError(400, '"text" is required and must be a string')

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()
    plaintext = args["text"].encode("utf-8")

    chunk_size = 128 - 2 * hashes.SHA256().digest_size - 2
    padding_scheme = padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None,
    )

    decrypted = bytearray()
    for offset in range(0, len(plaintext), chunk_size):
        encrypted = public_key.encrypt(plaintext[offset:offset + chunk_size], padding_scheme)
        decrypted.extend(private_key.decrypt(encrypted, padding_scheme))

    return decrypted.decode("utf-8")
