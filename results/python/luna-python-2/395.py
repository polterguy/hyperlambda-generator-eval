from urllib.parse import urlparse
import re

import requests
from lxml import etree

from runtime import HttpError


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url is required.")

    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise HttpError(400, "url must be an HTTP or HTTPS address.")

    try:
        result = requests.get(url, timeout=20)
        result.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Could not download the sitemap.")

    content = result.content
    if re.search(rb"<!\s*(?:DOCTYPE|ENTITY)\b", content, re.IGNORECASE):
        raise HttpError(502, "The sitemap contains unsupported XML declarations.")

    try:
        parser = etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False)
        root = etree.fromstring(content, parser)
    except (etree.XMLSyntaxError, ValueError):
        raise HttpError(502, "The downloaded document is not valid XML.")

    def local_name(element):
        return etree.QName(element).localname

    if local_name(root) != "urlset":
        return []

    locations = []
    for url_element in root:
        if local_name(url_element) != "url":
            continue
        for child in url_element:
            if local_name(child) == "loc":
                locations.append("".join(child.itertext()).strip())

    return locations
