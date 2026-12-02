from runtime import HttpError


def handle(args, request, response):
    email = args.get("email")
    if not isinstance(email, str):
        raise HttpError(400, "email must be a string")

    local, separator, domain = email.partition("@")
    if not separator or not local:
        raise HttpError(400, "email must include a local part and an @")

    return local[0] + "****@" + domain
