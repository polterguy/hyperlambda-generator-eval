from runtime import HttpError


def handle(args, request, response):
    email = args.get("email")
    if not isinstance(email, str):
        raise HttpError(400, "email must be a string")

    local, separator, domain = email.partition("@")
    if not separator or not local or not domain:
        raise HttpError(400, "email must contain a local part and domain")

    return local[0] + "****@" + domain
