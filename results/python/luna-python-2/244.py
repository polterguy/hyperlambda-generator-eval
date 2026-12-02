from urllib.parse import urlsplit

from runtime import HttpError


def handle(args, request, response):
    website = args.get("website")
    if not isinstance(website, str) or not website.strip():
        raise HttpError(400, "website is required and must be a valid URL")

    try:
        parsed = urlsplit(website)
        valid = (
            parsed.scheme.lower() in ("http", "https")
            and parsed.hostname is not None
            and not any(char.isspace() or ord(char) < 32 for char in website)
        )
        if parsed.port is not None and not (1 <= parsed.port <= 65535):
            valid = False
    except ValueError:
        valid = False

    if not valid:
        raise HttpError(400, "website must be a valid URL")

    return {"website": website}
