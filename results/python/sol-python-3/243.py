import re

from runtime import HttpError


_LOCAL_PART = re.compile(
    r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+"
    r"(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
)
_DOMAIN_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")


def handle(args, request, response):
    email = args.get("email")
    if not isinstance(email, str) or len(email) > 254:
        raise HttpError(400, "email must be a valid email address")

    local, separator, domain = email.partition("@")
    labels = domain.split(".")
    if (
        not separator
        or len(local) > 64
        or not _LOCAL_PART.fullmatch(local)
        or len(labels) < 2
        or not all(_DOMAIN_LABEL.fullmatch(label) for label in labels)
    ):
        raise HttpError(400, "email must be a valid email address")

    return {"email": email}
