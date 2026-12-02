import re

from runtime import HttpError


_LOCAL_PART = re.compile(
    r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+"
    r"(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*\Z"
)
_DOMAIN_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\Z")


def handle(args, request, response):
    email = args.get("email")
    if not isinstance(email, str) or len(email) > 254 or email.count("@") != 1:
        raise HttpError(400, "A valid email address is required.")

    local, domain = email.rsplit("@", 1)
    labels = domain.split(".")

    if (
        not local
        or len(local) > 64
        or not _LOCAL_PART.fullmatch(local)
        or len(labels) < 2
        or any(not label or len(label) > 63 or not _DOMAIN_LABEL.fullmatch(label) for label in labels)
    ):
        raise HttpError(400, "A valid email address is required.")

    return {"email": email}
