from urllib.parse import urlsplit

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "argument 'url' is required and must be a non-empty string")

    url = url.strip()
    try:
        authority = urlsplit(url).netloc
    except ValueError:
        raise HttpError(400, "invalid URL")

    if not authority:
        raise HttpError(
            400,
            "url must contain a scheme followed by '://' and an authority, "
            "e.g. 'https://example.com/path'",
        )

    return authority
