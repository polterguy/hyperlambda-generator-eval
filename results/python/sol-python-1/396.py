import xml.etree.ElementTree as ET

import requests
from runtime import HttpError


def handle(args, request, response):
    base = "https://crawler-test.com"
    try:
        sitemap = requests.get(f"{base}/test_sitemap.xml", timeout=15)
        sitemap.raise_for_status()
        root = ET.fromstring(sitemap.content)
    except (requests.RequestException, ET.ParseError) as exc:
        raise HttpError(502, "Could not download or parse the sitemap") from exc

    counts = {"internal": 0, "external": 0}
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] == "loc":
            address = (element.text or "").strip()
            if address:
                counts["internal" if address.startswith(base) else "external"] += 1
    return counts
