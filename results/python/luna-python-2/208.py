import secrets
import string


def handle(args, request, response):
    alphabet = string.ascii_letters + string.digits
    value = "".join(secrets.choice(alphabet) for _ in range(12))
    return len(value)
