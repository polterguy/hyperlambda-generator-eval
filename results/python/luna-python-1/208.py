import secrets


def handle(args, request, response):
    value = secrets.token_hex(6)
    return len(value)
