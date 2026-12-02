import xml.etree.ElementTree as ET

import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url is required")

    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        raise HttpError(400, "url must use HTTP or HTTPS")

    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to download the sitemap")

    try:
        root = ET.fromstring(result.content)
    except ET.ParseError:
        raise HttpError(502, "The sitemap contains invalid XML")

    def local_name(tag):
        return tag.rsplit("}", 1)[-1]

    if local_name(root.tag) != "urlset":
        raise HttpError(502, "The XML document is not a sitemap urlset")

    locations = []
    for url_element in root:
        if local_name(url_element.tag) != "url":
            continue
        for element in url_element:
            if local_name(element.tag) == "loc":
                locations.append("".join(element.itertext()).strip())

    return locations
