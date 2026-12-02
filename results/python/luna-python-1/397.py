import xml.etree.ElementTree as ET

import requests
from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url is required.")

    url = url.strip()
    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to download the sitemap.")

    try:
        root = ET.fromstring(result.content)
    except ET.ParseError:
        raise HttpError(502, "The sitemap contains invalid XML.")

    locations = []
    for element in root.iter():
        tag = element.tag
        if isinstance(tag, str) and tag.rsplit("}", 1)[-1] == "loc":
            locations.append("".join(element.itertext()).strip())

    return locations
