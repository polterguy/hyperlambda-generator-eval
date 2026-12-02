import xml.etree.ElementTree as ET

import requests
from runtime import HttpError

SITEMAP_URL = "https://crawler-test.com/test_sitemap.xml"
INTERNAL_PREFIX = "https://crawler-test.com"


def handle(args, request, response):
    try:
        sitemap = requests.get(SITEMAP_URL, timeout=(5, 20))
        sitemap.raise_for_status()
        root = ET.fromstring(sitemap.content)
    except (requests.RequestException, ET.ParseError) as exc:
        raise HttpError(502, "Could not download or parse the sitemap.") from exc

    counts = {"internal": 0, "external": 0}
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] != "loc":
            continue
        address = (element.text or "").strip()
        if address:
            key = "internal" if address.startswith(INTERNAL_PREFIX) else "external"
            counts[key] += 1

    return counts
