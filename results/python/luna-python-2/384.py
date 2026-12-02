from runtime import HttpError


def _is_valid_email(value):
    if not value or len(value) > 254 or value.count("@") != 1:
        return False

    local, domain = value.rsplit("@", 1)
    if not local or len(local) > 64 or not domain:
        return False

    # A conventional unquoted email local part.
    atom_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!#$%&'*+-/=?^_`{|}~.")
    if any(char not in atom_chars for char in local):
        return False
    if local.startswith(".") or local.endswith(".") or ".." in local:
        return False

    try:
        ascii_domain = domain.encode("idna").decode("ascii")
    except UnicodeError:
        return False

    if len(ascii_domain) > 253 or "." not in ascii_domain:
        return False

    labels = ascii_domain.split(".")
    if any(
        not label
        or len(label) > 63
        or label.startswith("-")
        or label.endswith("-")
        or any(not (char.isalnum() or char == "-") for char in label)
        for label in labels
    ):
        return False

    return len(labels[-1]) >= 2


def handle(args, request, response):
    emails = args.get("emails")
    if not isinstance(emails, list) or any(not isinstance(email, str) for email in emails):
        raise HttpError(400, '"emails" must be a list of strings')

    valid = []
    invalid = []
    for email in emails:
        (valid if _is_valid_email(email) else invalid).append(email)

    return {"valid": valid, "invalid": invalid}
