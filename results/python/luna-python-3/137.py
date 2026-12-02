import re

from runtime import HttpError


def handle(args, request, response):
    code = args.get("code")
    if not isinstance(code, str):
        raise HttpError(400, "code must be a string")
    if re.fullmatch(r"[A-Z]{3}[0-9]{3}", code) is None:
        raise HttpError(400, "code is invalid")
    return "OK"
