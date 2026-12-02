from urllib.parse import urlsplit

from runtime import HttpError


def handle(args, request, response):
    website = args.get("website")
    if not isinstance(website, str) or not website.strip():
        raise HttpError(400, "A valid website URL is required.")

    try:
        parsed = urlsplit(website)
        valid = (
            parsed.scheme.lower() in ("http", "https")
            and bool(parsed.hostname)
            and not any(char.isspace() for char in website)
        )
        if parsed.port is not None and not (1 <= parsed.port <= 65535):
            valid = False
    except ValueError:
        valid = False

    if not valid:
        raise HttpError(400, "A valid website URL is required.")

    return {"website": website}
