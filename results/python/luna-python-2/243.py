from runtime import HttpError


def handle(args, request, response):
    email = args.get("email")
    if not isinstance(email, str):
        raise HttpError(400, "A valid email address is required.")

    if len(email) > 254 or email.count("@") != 1:
        raise HttpError(400, "A valid email address is required.")

    local, domain = email.rsplit("@", 1)
    atom = r"A-Za-z0-9!#$%&'*+/=?^_`{|}~-"
    label = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    import re

    if (
        not local
        or len(local) > 64
        or not re.fullmatch(rf"[{atom}]+(?:\.[{atom}]+)*", local)
        or not domain
        or len(domain) > 253
        or not re.fullmatch(rf"{label}(?:\.{label})+", domain)
    ):
        raise HttpError(400, "A valid email address is required.")

    return {"email": email}
