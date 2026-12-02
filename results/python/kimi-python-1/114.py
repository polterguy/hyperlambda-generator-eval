from runtime import HttpError


def handle(args, request, response):
    email = args.get("email")
    if email is None:
        raise HttpError(400, "Missing mandatory argument: email")
    if not isinstance(email, str):
        raise HttpError(400, "Argument 'email' must be a string")

    local, sep, domain = email.rpartition("@")
    if not sep or not local or not domain:
        raise HttpError(400, "Argument 'email' must be a valid email address containing '@'")

    return local[0] + "****@" + domain
