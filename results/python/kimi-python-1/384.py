import re

from runtime import HttpError

# Practical email address validator (RFC 5322 subset).
_LOCAL_PART = r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
_LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
_DOMAIN = rf"{_LABEL}(?:\.{_LABEL})*"
_EMAIL_RE = re.compile(rf"^{_LOCAL_PART}@{_DOMAIN}$")


def is_valid_email(value):
    if not isinstance(value, str):
        return False
    if len(value) == 0 or len(value) > 254:
        return False
    if value.count("@") != 1:
        return False
    local, domain = value.rsplit("@", 1)
    if len(local) > 64:
        return False
    # Domain must contain at least one dot with a non-numeric TLD.
    if "." not in domain:
        return False
    tld = domain.rsplit(".", 1)[1]
    if len(tld) < 2 or tld.isdigit():
        return False
    return _EMAIL_RE.match(value) is not None


def handle(args, request, response):
    if "emails" not in args:
        raise HttpError(400, "missing mandatory argument: emails")
    emails = args["emails"]
    if not isinstance(emails, list) or not all(isinstance(e, str) for e in emails):
        raise HttpError(400, "argument 'emails' must be a list of strings")

    valid = []
    invalid = []
    for email in emails:
        if is_valid_email(email):
            valid.append(email)
        else:
            invalid.append(email)

    return {"valid": valid, "invalid": invalid}
