import hashlib

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    digest = hashlib.sha256(b"t5 rocks").hexdigest()
    return {"digest": digest}
