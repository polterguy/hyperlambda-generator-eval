import re
from urllib.parse import urlsplit

from runtime import HttpError


def handle(args, request, response):
    website = args.get("website")
    error_message = "website must be a valid HTTP or HTTPS URL"

    if (
        not isinstance(website, str)
        or not website
        or any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in website)
        or "\\" in website
        or re.search(r"%(?![0-9a-fA-F]{2})", website)
    ):
        raise HttpError(400, error_message)

    try:
        parsed = urlsplit(website)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError:
        raise HttpError(400, error_message) from None

    if parsed.scheme not in {"http", "https"} or not hostname:
        raise HttpError(400, error_message)

    return {"website": website}
