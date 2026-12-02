import re

from runtime import HttpError

# Practical email address validator (RFC 5322 subset).
_LOCAL_PART = r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
_DOMAIN_LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?"
_EMAIL_RE = re.compile(
    r"^(?P<local>" + _LOCAL_PART + r")@(?P<domain>" + _DOMAIN_LABEL + r"(?:\." + _DOMAIN_LABEL + r")+)$"
)


def is_valid_email(value):
    if not isinstance(value, str):
        return False
    if not value or len(value) > 254:
        return False
    match = _EMAIL_RE.match(value)
    if match is None:
        return False
    if len(match.group("local")) > 64:
        return False
    return True


def handle(args, request, response):
    if "emails" not in args:
        raise HttpError(400, "Missing mandatory argument: emails")

    emails = args["emails"]
    if not isinstance(emails, list):
        raise HttpError(400, "Argument 'emails' must be a list of strings")

    valid = []
    invalid = []
    for value in emails:
        if is_valid_email(value):
            valid.append(value)
        else:
            invalid.append(value)

    return {"valid": valid, "invalid": invalid}
