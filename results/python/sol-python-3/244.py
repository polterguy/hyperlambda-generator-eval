import ipaddress
import re
from urllib.parse import urlsplit

from runtime import HttpError


def is_website_url(value):
    if not isinstance(value, str) or not value:
        return False
    if any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in value):
        return False
    if "\\" in value or re.search(r"%(?![0-9a-fA-F]{2})", value):
        return False

    try:
        url = urlsplit(value)
        if url.scheme not in {"http", "https"} or not url.hostname:
            return False

        authority = url.netloc.rsplit("@", 1)[-1]
        if url.netloc.count("@") > 1:
            return False
        if url.port is not None and not 1 <= url.port <= 65535:
            return False

        if authority.startswith("["):
            if not re.fullmatch(r"\[[^\]]+\](?::[0-9]+)?", authority):
                return False
            ipaddress.IPv6Address(url.hostname)
            return True

        if not re.fullmatch(r"[^:]+(?::[0-9]+)?", authority):
            return False
        host = url.hostname.encode("idna").decode("ascii").removesuffix(".")
        return len(host) <= 253 and all(
            re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", label)
            for label in host.split(".")
        )
    except (ValueError, UnicodeError):
        return False


def handle(args, request, response):
    website = args.get("website")
    if not is_website_url(website):
        raise HttpError(400, "website must be a valid HTTP or HTTPS URL.")
    return {"website": website}
