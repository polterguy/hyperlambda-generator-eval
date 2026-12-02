import re

from runtime import HttpError

_LOCAL_PART = re.compile(
    r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+"
    r"(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
)
_DOMAIN_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")


def is_valid_email(value):
    local, separator, domain = value.rpartition("@")
    if not separator or len(local) > 64 or not _LOCAL_PART.fullmatch(local):
        return False

    try:
        domain = domain.encode("idna").decode("ascii")
    except UnicodeError:
        return False

    if len(local) + 1 + len(domain) > 254:
        return False

    labels = domain.split(".")
    return (
        len(labels) >= 2
        and not labels[-1].isdigit()
        and all(_DOMAIN_LABEL.fullmatch(label) for label in labels)
    )


def handle(args, request, response):
    emails = args.get("emails")
    if not isinstance(emails, list) or not all(isinstance(item, str) for item in emails):
        raise HttpError(400, "'emails' is required and must be a list of strings.")

    result = {"valid": [], "invalid": []}
    for email in emails:
        result["valid" if is_valid_email(email) else "invalid"].append(email)
    return result
