import hashlib


def handle(args, request, response):
    digest = hashlib.sha256("t5 rocks".encode("utf-8")).hexdigest()
    return {"digest": digest}
