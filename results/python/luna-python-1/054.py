import hashlib


def handle(args, request, response):
    return {"digest": hashlib.sha256(b"t5 rocks").hexdigest()}
