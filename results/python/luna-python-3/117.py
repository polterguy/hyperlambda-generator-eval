from urllib.parse import urlsplit

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url must be a non-empty string")

    try:
        parsed = urlsplit(url)
        # Accessing port validates malformed port numbers.
        _ = parsed.port
    except ValueError:
        raise HttpError(400, "url is invalid")

    if not parsed.scheme or not parsed.netloc:
        raise HttpError(400, "url must include a scheme and authority")

    return parsed.netloc
