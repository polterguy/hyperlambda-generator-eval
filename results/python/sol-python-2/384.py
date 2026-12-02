import re

from runtime import HttpError


_ATOM = r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+"
_LOCAL = re.compile(rf"{_ATOM}(?:\.{_ATOM})*")
_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")


def is_valid_email(value: str) -> bool:
    if len(value) > 254 or any(char.isspace() for char in value):
        return False

    local, separator, domain = value.rpartition("@")
    if not separator or len(local) > 64 or not _LOCAL.fullmatch(local):
        return False

    try:
        domain = domain.encode("idna").decode("ascii")
    except UnicodeError:
        return False

    labels = domain.split(".")
    return (
        len(local) + 1 + len(domain) <= 254
        and len(labels) >= 2
        and all(_LABEL.fullmatch(label) for label in labels)
        and not labels[-1].isdigit()
    )


def handle(args, request, response):
    emails = args.get("emails")
    if not isinstance(emails, list) or not all(isinstance(email, str) for email in emails):
        raise HttpError(400, "'emails' must be a list of strings.")

    result = {"valid": [], "invalid": []}
    for email in emails:
        result["valid" if is_valid_email(email) else "invalid"].append(email)
    return result
