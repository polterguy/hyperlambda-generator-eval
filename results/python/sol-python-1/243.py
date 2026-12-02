import re

from runtime import HttpError

_ATOM = r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+"
_LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
_EMAIL = re.compile(rf"{_ATOM}(?:\.{_ATOM})*@{_LABEL}(?:\.{_LABEL})+")


def handle(args, request, response):
    email = args.get("email")
    if (
        not isinstance(email, str)
        or len(email) > 254
        or email.find("@") > 64
        or _EMAIL.fullmatch(email) is None
    ):
        raise HttpError(400, "The email argument must be a valid email address.")
    return {"email": email}
