import re

from runtime import HttpError

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def handle(args, request, response):
    email = args.get("email")
    if email is None:
        raise HttpError(400, "missing mandatory argument: email")
    if not isinstance(email, str) or not EMAIL_RE.fullmatch(email):
        raise HttpError(400, "invalid email address")
    return {"email": email}
