import re

from runtime import HttpError

# Practical email validator: dot-atom local part, @, and a domain made of
# DNS labels with a dot and an alphabetic TLD of at least two characters.
_ATEXT = r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]"
_LABEL = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
_EMAIL_RE = re.compile(
    r"^" + _ATEXT + r"+(?:\." + _ATEXT + r"+)*"
    r"@"
    r"(?:" + _LABEL + r"\.)+"
    r"[A-Za-z]{2,63}$"
)


def _is_valid_email(value):
    if not isinstance(value, str):
        return False
    if len(value) > 254:
        return False
    at = value.rfind("@")
    if at <= 0 or at > 64:
        return False
    return _EMAIL_RE.match(value) is not None


def handle(args, request, response):
    if not isinstance(args, dict) or "emails" not in args or args["emails"] is None:
        raise HttpError(400, "Missing mandatory argument: emails")

    emails = args["emails"]
    if not isinstance(emails, list):
        raise HttpError(400, "Argument 'emails' must be a list of strings")

    valid = []
    invalid = []
    for item in emails:
        if not isinstance(item, str):
            raise HttpError(400, "Argument 'emails' must be a list of strings")
        if _is_valid_email(item):
            valid.append(item)
        else:
            invalid.append(item)

    return {"valid": valid, "invalid": invalid}
