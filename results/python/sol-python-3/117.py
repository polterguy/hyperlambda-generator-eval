from urllib.parse import urlsplit

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url or any(
        char.isspace() or ord(char) < 32 or ord(char) == 127 for char in url
    ):
        raise HttpError(400, "url must be a nonempty URL string")

    try:
        parts = urlsplit(url)
        valid = bool(parts.scheme and parts.netloc and parts.hostname)
        parts.port  # Validate the port if one is present.
    except ValueError:
        valid = False

    if not valid:
        raise HttpError(400, "url must include a scheme and a host")

    return parts.netloc
