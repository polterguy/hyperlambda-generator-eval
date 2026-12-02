import re

from runtime import HttpError


_LOCAL_PART = re.compile(
    r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+"
    r"(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
)
_DOMAIN_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")


def handle(args, request, response):
    email = args.get("email")
    if not isinstance(email, str) or email.count("@") != 1:
        raise HttpError(400, "email must be a valid email address")

    local, domain = email.split("@")
    if len(local) > 64 or not _LOCAL_PART.fullmatch(local):
        raise HttpError(400, "email must be a valid email address")

    try:
        ascii_domain = domain.encode("idna").decode("ascii")
    except UnicodeError:
        raise HttpError(400, "email must be a valid email address") from None

    labels = ascii_domain.split(".")
    if (
        len(local) + 1 + len(ascii_domain) > 254
        or len(labels) < 2
        or not all(_DOMAIN_LABEL.fullmatch(label) for label in labels)
        or labels[-1].isdigit()
    ):
        raise HttpError(400, "email must be a valid email address")

    return {"email": email}
