import secrets
import string


def handle(args, request, response):
    alphabet = string.ascii_letters + string.digits
    random_string = "".join(secrets.choice(alphabet) for _ in range(12))
    return len(random_string)
