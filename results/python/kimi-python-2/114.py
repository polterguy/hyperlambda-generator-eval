from runtime import HttpError, path, virtual, db_path, log


def mask_email(email):
    local, domain = email.split("@", 1)
    return local[0] + "****@" + domain


def handle(args, request, response):
    email = args.get("email")
    if email is None:
        raise HttpError(400, "Missing mandatory argument: email")
    if not isinstance(email, str) or not email:
        raise HttpError(400, "Argument email must be a non-empty string")
    if "@" not in email:
        raise HttpError(400, "Argument email must contain an '@' character")

    local, domain = email.split("@", 1)
    if not local or not domain:
        raise HttpError(400, "Argument email must have a non-empty local part and domain")

    return mask_email(email)
