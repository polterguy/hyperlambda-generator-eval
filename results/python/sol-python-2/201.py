from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from runtime import HttpError


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "The 'text' argument is required and must be a string.")

    try:
        plaintext = text.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "The 'text' argument must contain valid Unicode.") from None

    private_key = rsa.generate_private_key(public_exponent=65537, key_size=1024)
    public_key = private_key.public_key()
    digest = hashes.SHA256()
    oaep = padding.OAEP(mgf=padding.MGF1(digest), algorithm=digest, label=None)

    # RSA-OAEP can encrypt only a limited number of bytes per block.
    block_size = public_key.key_size // 8 - 2 * digest.digest_size - 2
    decrypted = bytearray()
    for offset in range(0, max(1, len(plaintext)), block_size):
        ciphertext = public_key.encrypt(plaintext[offset:offset + block_size], oaep)
        decrypted.extend(private_key.decrypt(ciphertext, oaep))

    return decrypted.decode("utf-8")
