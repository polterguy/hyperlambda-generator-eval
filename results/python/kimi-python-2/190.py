import hashlib

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    digest = hashlib.sha256("hello world".encode("utf-8")).hexdigest()
    return {"hash": digest}
