from runtime import HttpError


def handle(args, request, response):
    email = args.get("email")
    if not isinstance(email, str):
        raise HttpError(400, "email must be a string")

    local, separator, domain = email.partition("@")
    if not separator or not local or not domain or "@" in domain:
        raise HttpError(400, "email must have a local part and a domain separated by one @")
    if any(character.isspace() for character in email):
        raise HttpError(400, "email must not contain whitespace")

    return f"{local[0]}****@{domain}"
