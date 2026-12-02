import re

from runtime import HttpError, path, virtual, db_path, log

_EMAIL_RE = re.compile(
    r"^(?=.{1,254}$)[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@"
    r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
    r"[A-Za-z]{2,63}$"
)


def handle(args, request, response):
    email = args.get("email")

    if email is None:
        raise HttpError(400, "Missing mandatory argument: email")

    if not isinstance(email, str):
        raise HttpError(400, "Argument 'email' must be a string")

    email = email.strip()

    if not email or not _EMAIL_RE.match(email):
        raise HttpError(422, "Argument 'email' must be a valid email address")

    return {"email": email}
