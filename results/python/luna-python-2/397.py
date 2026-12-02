import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

import requests
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, '"url" must be a non-empty string')

    url = url.strip()
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, '"url" must be an HTTP or HTTPS address')

    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to download sitemap")

    try:
        root = ET.fromstring(result.content)
    except ET.ParseError:
        raise HttpError(502, "Unable to parse sitemap XML")

    locations = []
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] == "loc":
            locations.append("".join(element.itertext()).strip())

    return locations
