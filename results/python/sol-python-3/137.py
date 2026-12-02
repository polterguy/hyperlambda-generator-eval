import re

from runtime import HttpError

_CODE_PATTERN = re.compile(r"[A-Z]{3}[0-9]{3}")


def handle(args, request, response):
    code = args.get("code")
    if not isinstance(code, str) or _CODE_PATTERN.fullmatch(code) is None:
        raise HttpError(400, "code must consist of exactly three uppercase letters (A-Z) followed by three digits (0-9).")
    return "OK"
