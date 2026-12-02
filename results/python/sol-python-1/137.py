import re

from runtime import HttpError


def handle(args, request, response):
    code = args.get("code")
    if not isinstance(code, str) or re.fullmatch(r"[A-Z]{3}[0-9]{3}", code) is None:
        raise HttpError(400, "code must be a string containing exactly three uppercase letters (A-Z) followed by three digits (0-9).")
    return "OK"
