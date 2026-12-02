import re

from runtime import HttpError

_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def handle(args, request, response):
    email = args.get("email")
    if email is None:
        raise HttpError(400, "Missing mandatory argument: email")
    if not isinstance(email, str) or not _EMAIL_RE.match(email):
        raise HttpError(400, "Invalid email address")
    return {"email": email}
