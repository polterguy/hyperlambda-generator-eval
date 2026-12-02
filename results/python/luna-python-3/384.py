import re

from runtime import HttpError


_ATOM = re.compile(r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*\Z")
_DOMAIN_LABEL = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\Z")
_QUOTED_LOCAL = re.compile(r'"(?:[^"\\\r\n]|\\[ -~])*"\Z')


def _is_valid_email(value):
    if not value or len(value) > 254 or any(ch.isspace() for ch in value):
        return False

    if value.count("@") != 1:
        return False
    local, domain = value.rsplit("@", 1)
    if not local or len(local.encode("utf-8")) > 64 or not domain:
        return False

    if not (_ATOM.fullmatch(local) or _QUOTED_LOCAL.fullmatch(local)):
        return False

    try:
        domain = domain.encode("idna").decode("ascii")
    except UnicodeError:
        return False
    if len(domain) > 253:
        return False

    labels = domain.split(".")
    return len(labels) >= 2 and all(_DOMAIN_LABEL.fullmatch(label) for label in labels)


def handle(args, request, response):
    if "emails" not in args or not isinstance(args["emails"], list):
        raise HttpError(400, '"emails" must be a list of strings')

    emails = args["emails"]
    if any(not isinstance(value, str) for value in emails):
        raise HttpError(400, '"emails" must be a list of strings')

    valid = []
    invalid = []
    for email in emails:
        (valid if _is_valid_email(email) else invalid).append(email)

    return {"valid": valid, "invalid": invalid}
