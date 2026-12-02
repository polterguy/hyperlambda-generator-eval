from urllib.parse import urlsplit

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = args.get("url")
    if url is None:
        raise HttpError(400, "missing mandatory argument: url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url must be a non-empty string")

    try:
        parts = urlsplit(url.strip())
    except ValueError:
        raise HttpError(400, "invalid URL")

    if not parts.scheme or not parts.netloc:
        raise HttpError(
            400,
            "url must contain a scheme and authority, e.g. https://example.com/path",
        )

    return parts.netloc
