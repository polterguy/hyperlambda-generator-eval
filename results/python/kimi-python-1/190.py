import hashlib


def handle(args, request, response):
    return {"hash": hashlib.sha256(b"hello world").hexdigest()}
