from urllib.parse import urlparse

from runtime import HttpError


def handle(args, request, response):
    website = args.get("website")

    if website is None:
        raise HttpError(400, "Missing mandatory argument: website")
    if not isinstance(website, str) or not website.strip():
        raise HttpError(400, "Argument 'website' must be a non-empty string")

    parsed = urlparse(website)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, "Argument 'website' must be a valid URL")

    return {"website": website}
