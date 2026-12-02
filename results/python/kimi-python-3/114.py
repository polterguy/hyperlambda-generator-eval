from runtime import HttpError


def handle(args, request, response):
    email = args.get("email")
    if not isinstance(email, str) or not email:
        raise HttpError(400, "A non-empty string argument 'email' is required.")

    local, sep, domain = email.partition("@")
    if not sep or not local or not domain:
        raise HttpError(400, "Invalid email address: expected '<local>@<domain>'.")

    return local[0] + "****@" + domain
