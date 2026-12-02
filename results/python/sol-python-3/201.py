from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "text is required and must be a string")

    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "text must contain valid Unicode")

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()
    digest = hashes.SHA256()
    oaep = padding.OAEP(mgf=padding.MGF1(digest), algorithm=digest, label=None)

    # OAEP limits the number of plaintext bytes in each RSA block.
    block_size = public_key.key_size // 8 - 2 * digest.digest_size - 2
    ciphertext = [
        public_key.encrypt(data[start : start + block_size], oaep)
        for start in range(0, max(1, len(data)), block_size)
    ]
    plaintext = b"".join(private_key.decrypt(block, oaep) for block in ciphertext)
    return plaintext.decode("utf-8")
