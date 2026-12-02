import re

from runtime import HttpError

_PATTERN = re.compile(r"[A-Z]{3}[0-9]{3}")


def handle(args, request, response):
    code = args.get("code")
    if code is None:
        raise HttpError(400, "Missing mandatory argument: code")
    if not isinstance(code, str) or _PATTERN.fullmatch(code) is None:
        raise HttpError(400, "Invalid code: must be exactly three upper-case letters followed by exactly three digits")
    return "OK"
