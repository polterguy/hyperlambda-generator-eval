import re

from runtime import HttpError


_EMAIL_RE = re.compile(
    r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@"
    r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
    r"[A-Za-z]{2,63}"
)


def handle(args, request, response):
    email = args.get("email")
    if not isinstance(email, str) or len(email) > 254 or not _EMAIL_RE.fullmatch(email):
        raise HttpError(400, "A valid email address is required.")
    local, domain = email.rsplit("@", 1)
    if len(local) > 64 or ".." in local:
        raise HttpError(400, "A valid email address is required.")
    return {"email": email}
