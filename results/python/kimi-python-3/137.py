import re

from runtime import HttpError

_PATTERN = re.compile(r"[A-Z]{3}[0-9]{3}")


def handle(args, request, response):
    code = args.get("code")
    if not isinstance(code, str) or not _PATTERN.fullmatch(code):
        raise HttpError(400, "code must be exactly three upper-case letters followed by exactly three digits")
    return "OK"
