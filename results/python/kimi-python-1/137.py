import re

from runtime import HttpError, path, virtual, db_path, log

PATTERN = re.compile(r"^[A-Z]{3}[0-9]{3}$")


def handle(args, request, response):
    if not isinstance(args, dict) or "code" not in args:
        raise HttpError(400, "Missing mandatory argument: code")

    code = args["code"]

    if not isinstance(code, str) or not PATTERN.fullmatch(code):
        raise HttpError(400, "Invalid code: must be exactly three upper-case letters followed by exactly three digits")

    return "OK"
