import ipaddress
import re
from urllib.parse import urlsplit

from runtime import HttpError


def _is_website_url(value):
    if not isinstance(value, str) or not value:
        return False
    if any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value):
        return False
    if re.search(r'[\\<>"{}|^`]|%(?![0-9a-fA-F]{2})', value):
        return False

    try:
        url = urlsplit(value)
        host = url.hostname
        if url.scheme not in {"http", "https"} or not host:
            return False
        _ = url.port

        authority = url.netloc.rsplit("@", 1)[-1]
        if authority.startswith("["):
            if not re.fullmatch(r"\[[^\]]+\](?::[0-9]+)?", authority):
                return False
            return isinstance(ipaddress.ip_address(host), ipaddress.IPv6Address)

        if authority.endswith(":"):
            return False
        domain = host.encode("idna").decode("ascii").removesuffix(".")
        return len(domain) <= 253 and all(
            re.fullmatch(r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", label)
            for label in domain.split(".")
        )
    except (ValueError, UnicodeError):
        return False


def handle(args, request, response):
    website = args.get("website")
    if not _is_website_url(website):
        raise HttpError(400, "website must be a valid HTTP or HTTPS URL.")
    return {"website": website}
