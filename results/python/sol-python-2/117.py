from urllib.parse import urlsplit

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url or any(
        char.isspace() or ord(char) < 32 or ord(char) == 127 for char in url
    ):
        raise HttpError(400, "url must be a valid URL string")

    try:
        parts = urlsplit(url)
        if not parts.scheme or not parts.hostname:
            raise ValueError
        # Accessing the port validates it without changing the returned authority.
        _ = parts.port
    except ValueError:
        raise HttpError(400, "url must include a valid scheme and authority") from None

    return parts.netloc
