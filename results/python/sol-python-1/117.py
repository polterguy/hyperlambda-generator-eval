from urllib.parse import urlsplit

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url or any(c.isspace() for c in url):
        raise HttpError(400, "url must be a valid URL string")

    try:
        parts = urlsplit(url)
        if not parts.scheme or not parts.hostname:
            raise ValueError
        _ = parts.port
    except ValueError:
        raise HttpError(400, "url must include a scheme and a valid authority") from None

    return parts.netloc
