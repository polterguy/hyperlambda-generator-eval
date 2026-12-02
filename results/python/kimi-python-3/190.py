import hashlib


def handle(args, request, response):
    digest = hashlib.sha256(b"hello world").hexdigest()
    return {"hash": digest}
